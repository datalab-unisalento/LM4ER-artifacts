"""Fetch SDM data model descriptions from smart-data-models GitHub repos.

For each <subject, datamodelname> entry in the taxonomy, locate the
corresponding repo URL in the official list, shallow-clone it (once per
repo, reused for siblings), and extract the description text from the
data model's README.md. Emit an enriched taxonomy with a `description`
field per entry, consumable by similarity_baseline.py.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path


def load_official_list(path: str) -> dict[str, str]:
    """Return mapping subject -> repo clone URL."""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    mapping: dict[str, str] = {}
    for entry in data.get("officialList", []):
        repo = entry.get("repoName", "")
        link = entry.get("repoLink", "")
        if not repo.startswith("dataModel.") or not link:
            continue
        subject = repo[len("dataModel."):]
        mapping[subject] = link
    return mapping


def shallow_clone(url: str, dest: Path) -> bool:
    if dest.exists():
        return True
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        subprocess.run(
            ["git", "clone", "--depth", "1", "--quiet", url, str(dest)],
            check=True,
            stderr=subprocess.PIPE,
        )
        return True
    except subprocess.CalledProcessError as exc:
        sys.stderr.write(
            f"  clone failed for {url}: {exc.stderr.decode(errors='ignore').strip()}\n"
        )
        return False


def extract_description(readme_path: Path) -> str:
    """Pull the description paragraph(s) out of an SDM README.

    Strategy:
      1. If a '## Description' (or 'Description') section exists, take
         everything between it and the next '## ' heading.
      2. Else, return the first non-empty, non-heading paragraph.
    Returned text is stripped of markdown noise (links, images, code fences).
    """
    try:
        text = readme_path.read_text(encoding="utf-8", errors="ignore")
    except FileNotFoundError:
        return ""

    desc = ""
    m = re.search(
        r"^#{1,6}\s*Description\s*$(.*?)(?=^#{1,6}\s|\Z)",
        text,
        flags=re.MULTILINE | re.IGNORECASE | re.DOTALL,
    )
    if m:
        desc = m.group(1)
    else:
        for para in re.split(r"\n\s*\n", text):
            p = para.strip()
            if not p or p.startswith("#") or p.startswith("```"):
                continue
            desc = p
            break

    desc = re.sub(r"```.*?```", " ", desc, flags=re.DOTALL)
    desc = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", desc)
    desc = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", desc)
    desc = re.sub(r"[`*_>#]+", " ", desc)
    desc = re.sub(r"\s+", " ", desc).strip()
    return desc


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument(
        "--taxonomy",
        default="../../prompts/shared/subject_datamodelnames_list.json",
        help="Input taxonomy JSON list of {subject, datamodelname}.",
    )
    p.add_argument(
        "--official-list",
        default="../../prompts/shared/sdm_official_repos.json",
        help="SDM official repo list JSON.",
    )
    p.add_argument(
        "--cache-dir",
        default="/tmp/sdm_cache",
        help="Local dir for shallow clones (reused across runs).",
    )
    p.add_argument(
        "--out",
        default="../../prompts/shared/subject_datamodelnames_list_with_desc.json",
        help="Enriched taxonomy output path.",
    )
    p.add_argument(
        "--max-desc-chars",
        type=int,
        default=1200,
        help="Truncate description to this many characters.",
    )
    p.add_argument(
        "--cleanup",
        action="store_true",
        help="Remove cache dir after successful run.",
    )
    args = p.parse_args()

    taxonomy = json.load(open(args.taxonomy, "r", encoding="utf-8"))
    subject_to_url = load_official_list(args.official_list)
    cache_root = Path(args.cache_dir)

    by_subject: dict[str, list[dict]] = {}
    for entry in taxonomy:
        by_subject.setdefault(entry["subject"], []).append(entry)

    enriched: list[dict] = []
    missing_repo: list[str] = []
    missing_readme: list[str] = []

    for subject, entries in sorted(by_subject.items()):
        url = subject_to_url.get(subject)
        repo_dir = cache_root / f"dataModel.{subject}"

        if not url:
            missing_repo.append(subject)
            sys.stderr.write(f"[skip] no repo URL for subject={subject}\n")
            for e in entries:
                enriched.append({**e, "description": ""})
            continue

        sys.stderr.write(f"[clone] {subject} <- {url}\n")
        ok = shallow_clone(url, repo_dir)
        if not ok:
            for e in entries:
                enriched.append({**e, "description": ""})
            continue

        for e in entries:
            dm = e["datamodelname"]
            readme = repo_dir / dm / "README.md"
            desc = extract_description(readme) if readme.exists() else ""
            if not desc:
                missing_readme.append(f"{subject}/{dm}")
            if len(desc) > args.max_desc_chars:
                desc = desc[: args.max_desc_chars].rsplit(" ", 1)[0] + " ..."
            enriched.append({**e, "description": desc})

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(enriched, f, ensure_ascii=False, indent=2)

    n = len(enriched)
    n_with_desc = sum(1 for e in enriched if e["description"])
    print(
        f"Wrote {out_path}  entries={n}  with_description={n_with_desc}  "
        f"missing_repo={len(missing_repo)}  missing_readme={len(missing_readme)}"
    )
    if missing_repo:
        print("  missing_repo subjects:", sorted(set(missing_repo)))
    if missing_readme:
        print(
            f"  missing_readme ({len(missing_readme)}): "
            f"{missing_readme[:5]}{' ...' if len(missing_readme) > 5 else ''}"
        )

    if args.cleanup and cache_root.exists():
        shutil.rmtree(cache_root)
        print(f"Removed cache dir {cache_root}")


if __name__ == "__main__":
    main()
