"""
Benchmark A (263 SDM entities, 21 models) on a workstation with Ollama.

Adapted from code/benchmark_b/LM4ER_ollama.py. Differences:
  - inputs: data/sdm_samples/benchmark_a_263 (263 entities)
  - taxonomy and prompt: prompts/benchmark_a
  - model list: the 21 models of the article's Benchmark A section
  - options --models, --limit and --output-dir for partial or test runs

Run from this folder, e.g.:
  cd code/benchmark_a_workstation
  python LM4ER_ollama_benchmark_a.py                          # full run
  python LM4ER_ollama_benchmark_a.py --models qwen2.5:0.5b --limit 2 --output-dir /tmp/test

Requires a running Ollama server on localhost:11434 with the models pulled.
"""
import argparse
import glob
import json
import os
import time

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_DATA = os.path.normpath(os.path.join(HERE, "..", "..", "data"))
REPO_PROMPTS = os.path.normpath(os.path.join(HERE, "..", "..", "prompts"))

BENCHMARK_A_MODELS = [
    "gemma4:e2b", "qwen2.5:0.5b", "llama3.2:1b", "gemma3:1b", "qwen2.5:1.5b",
    "qwen3.5:2b", "ministral-3:3b", "qwen2.5:3b", "llama3.2:3b", "phi4-mini:3.8b",
    "qwen3:4b-instruct", "qwen3.5:4b", "nemotron-3-nano:4b", "gemma3:4b",
    "qwen3:0.6b", "qwen3:1.7b", "qwen2.5-coder:0.5b", "qwen2.5-coder:1.5b",
    "qwen2.5-coder:3b", "opencoder:1.5b", "cogito:3b",
]

parser = argparse.ArgumentParser(description="Run LM4ER Benchmark A experiments with Ollama models")
parser.add_argument("--prompt_file", default=os.path.join(REPO_PROMPTS, "benchmark_a", "identify_subject_datamodelname_from_list.md"),
                    help="Path to the prompt markdown file")
parser.add_argument("--subject_list_file", default=os.path.join(REPO_PROMPTS, "benchmark_a", "subject_datamodelnames.md"),
                    help="Path to the taxonomy (subject and data-model names) file")
parser.add_argument("--models", nargs="*", default=BENCHMARK_A_MODELS, help="Model tags to run (default: all 21)")
parser.add_argument("--limit", type=int, default=0, help="Use only the first N entities (0 = all 263)")
parser.add_argument("--output-dir", default=os.path.join(REPO_DATA, "results", "benchmark_a", "workstation", "model_results"),
                    help="Folder for the result files")
args = parser.parse_args()

jsondl_files = sorted(glob.glob(os.path.join(REPO_DATA, "sdm_samples", "benchmark_a_263", "*")))
if args.limit:
    jsondl_files = jsondl_files[: args.limit]
print(f"Entities: {len(jsondl_files)}")

with open(args.subject_list_file, "r", encoding="utf-8") as f:
    subject_datamodelnames_list = f.read()
with open(args.prompt_file, "r", encoding="utf-8") as f:
    prompt = f.read()
print(f"Prompt: {args.prompt_file}")
os.makedirs(args.output_dir, exist_ok=True)


def ask_ollama(prompt_text, model_name):
    """Query one Ollama model. Options match the Benchmark B workstation runs."""
    url = "http://localhost:11434/api/generate"
    payload = {
        "model": model_name,
        "prompt": prompt_text,
        "stream": False,
        "format": "json",
        "options": {
            "temperature": 0.4,
            "num_ctx": 2048,
            "batch": 1024,
            "threads": 6,
        },
    }
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError:
        return {"error": "Could not connect to Ollama on localhost:11434"}
    except Exception as e:
        return {"error": str(e)}


SELECTED_KEYS = ["model", "created_at", "response", "done", "done_reason", "total_duration", "load_duration",
                 "prompt_eval_count", "prompt_eval_duration", "eval_count", "eval_duration"]
prompt_name = os.path.basename(args.prompt_file).replace(".md", "")
all_results = []

for model in args.models:
    model_results = []
    print(f"experimenting with model: {model}")
    for jsonld_file in jsondl_files:
        try:
            with open(jsonld_file, "r", encoding="utf-8") as f:
                entity_json = json.load(f)
        except json.JSONDecodeError as e:
            print(f"Error decoding JSON from {jsonld_file}: {e}")
            continue
        formatted_prompt = prompt.format(
            entity_json=json.dumps(entity_json, indent=2),
            subject_datamodelnames_list=subject_datamodelnames_list,
            target_subject="",
            target_datamodelname="",
            target_model_spec="",
        )
        response = ask_ollama(formatted_prompt, model)
        result = {key: response.get(key, None) for key in SELECTED_KEYS}
        if "error" in response:
            result["response"] = f"Error: {response['error']}"
        result["file"] = os.path.relpath(jsonld_file, HERE)
        model_results.append(result)
        all_results.append(result)

    timestamp = time.strftime("%Y%m%d_%H%M%S")
    model_file = os.path.join(args.output_dir, f"results_{prompt_name}_{model.replace(':', '_')}_{timestamp}.json")
    with open(model_file, "w", encoding="utf-8") as f:
        json.dump(model_results, f, ensure_ascii=False, indent=2)

timestamp = time.strftime("%Y%m%d_%H%M%S")
output_file = os.path.join(args.output_dir, f"all_results_{prompt_name}_{timestamp}.json")
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(all_results, f, ensure_ascii=False, indent=2)
print(f"Wrote {len(all_results)} results to {output_file}")
