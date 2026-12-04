"""Similarity-based baselines for SDM classification (constrained path).

Top-1 prediction per input entity using:
  (1) TF-IDF cosine over unigram+bigram terms (no GPU, no training)
  (2) Dense embedding cosine via sentence-transformers (all-MiniLM-L6-v2)

Outputs one JSON record per entity so the existing scoring pipeline
can ingest the results alongside the LLM runs.
"""

import argparse
import glob
import json
import os
import re
import time
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# Filename pattern observed in samples/:
#   {Domain}.dataModel.{Subject}.{datamodelname}_examples_example.jsonld
# Also tolerate the paper-quoted variant:
#   dataModel.{Subject}.{datamodelname}_examples.jsonld
_GOLD_RE = re.compile(
    r"(?:[A-Za-z0-9]+\.)?dataModel\.(?P<subject>[^.]+)\."
    r"(?P<dm>.+?)_examples(?:_example)?\.jsonld$"
)


def entity_to_text(entity_path: str) -> str:
    """Flatten a JSON-LD entity into a single bag-of-tokens string."""
    with open(entity_path, "r", encoding="utf-8") as f:
        obj = json.load(f)
    parts: list[str] = []

    def walk(node):
        if isinstance(node, dict):
            for k, v in node.items():
                parts.append(str(k))
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)
        else:
            parts.append(str(node))

    walk(obj)
    return " ".join(parts)


def load_taxonomy(taxonomy_path: str) -> list[dict]:
    with open(taxonomy_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError(f"Taxonomy at {taxonomy_path} is not a JSON list.")
    return data


def taxonomy_to_text(entry: dict) -> str:
    s = f"{entry['subject']} {entry['datamodelname']}"
    desc = entry.get("description")
    if desc:
        s += " " + str(desc)
    return s


def parse_gold(filename: str) -> tuple[str, str]:
    base = os.path.basename(filename)
    m = _GOLD_RE.search(base)
    if not m:
        raise ValueError(f"Cannot parse gold labels from filename: {base}")
    return m.group("subject"), m.group("dm")


def run_tfidf(entity_texts: list[str],
              taxonomy_texts: list[str]) -> np.ndarray:
    vec = TfidfVectorizer(ngram_range=(1, 2), lowercase=True)
    matrix = vec.fit_transform(entity_texts + taxonomy_texts)
    n_e = len(entity_texts)
    return cosine_similarity(matrix[:n_e], matrix[n_e:])


def run_dense(
    entity_texts: list[str],
    taxonomy_texts: list[str],
    model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
) -> np.ndarray:
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(model_name)
    e_emb = model.encode(
        entity_texts, normalize_embeddings=True, show_progress_bar=False
    )
    t_emb = model.encode(
        taxonomy_texts, normalize_embeddings=True, show_progress_bar=False
    )
    return np.asarray(e_emb) @ np.asarray(t_emb).T


def main():
    p = argparse.ArgumentParser(
        description="Similarity baselines for SDM classification."
    )
    p.add_argument("--samples-glob", default="../../data/sdm_samples/benchmark_b_228/*.jsonld")
    p.add_argument(
        "--taxonomy",
        default="../../prompts/shared/subject_datamodelnames_list.json",
        help="Path to SDM taxonomy JSON list.",
    )
    p.add_argument("--method", choices=["tfidf", "dense"], required=True)
    p.add_argument(
        "--dense-model",
        default="sentence-transformers/all-MiniLM-L6-v2",
        help="HF model id for the dense baseline (ignored for tfidf).",
    )
    p.add_argument("--out", required=True, help="Output JSONL path.")
    args = p.parse_args()

    files = sorted(glob.glob(args.samples_glob))
    if not files:
        raise SystemExit(f"No files matched: {args.samples_glob}")

    entity_texts = [entity_to_text(f) for f in files]
    taxonomy = load_taxonomy(args.taxonomy)
    taxonomy_texts = [taxonomy_to_text(t) for t in taxonomy]

    t0 = time.perf_counter()
    if args.method == "tfidf":
        sim = run_tfidf(entity_texts, taxonomy_texts)
    else:
        sim = run_dense(entity_texts, taxonomy_texts, args.dense_model)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    n_sem = n_dmem = 0
    with open(args.out, "w", encoding="utf-8") as out:
        for i, f in enumerate(files):
            top = int(np.argmax(sim[i]))
            pred = taxonomy[top]
            gold_subject, gold_dm = parse_gold(f)
            sem = int(pred["subject"] == gold_subject)
            dmem = int(pred["datamodelname"] == gold_dm)
            n_sem += sem
            n_dmem += dmem
            rec = {
                "file": f,
                "method": args.method,
                "predicted_subject": pred["subject"],
                "predicted_datamodelname": pred["datamodelname"],
                "gold_subject": gold_subject,
                "gold_datamodelname": gold_dm,
                "sem": sem,
                "dmem": dmem,
                "score": float(sim[i, top]),
            }
            out.write(json.dumps(rec) + "\n")

    n = len(files)
    print(
        f"Method={args.method}  N={n}  "
        f"SEM={n_sem / n:.3f}  DMEM={n_dmem / n:.3f}  "
        f"Total={elapsed_ms:.1f}ms  Avg={elapsed_ms / n:.2f}ms/entity"
    )


if __name__ == "__main__":
    main()
