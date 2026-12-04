import json
import glob
import time
import argparse
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from dotenv import load_dotenv
import openai
import anthropic

load_dotenv()

print("\n-----------------------------------------\n")

# ---------------------------------------------------------------------------
# Commercial models selected for experiments
# ---------------------------------------------------------------------------
#
# OpenAI  (GPT-5 family — nano / mini / full)
#   gpt-5-nano-2025-08-07  — smallest/cheapest, fast structured output
#   gpt-5-mini-2025-08-07  — mid-tier, cost-efficient
#   gpt-5-2025-08-07       — largest/most capable GPT-5 model
#
# Anthropic
#   claude-opus-4-6           — most capable Claude model
#   claude-sonnet-4-6         — balanced performance/cost
#   claude-haiku-4-5-20251001 — fast and cheap, good JSON output compliance
#
# OpenRouter  (OpenAI-compatible; focused on Google Gemini 2.5 latest)
#   google/gemini-2.5-flash-preview-05-20  — latest Gemini 2.5 Flash
#   google/gemini-2.5-pro-preview-06-05    — latest Gemini 2.5 Pro
#   mistralai/mistral-large-2411           — Mistral Large, structured tasks
#   x-ai/grok-3-mini-beta                  — xAI Grok 3 Mini
# ---------------------------------------------------------------------------

openai_models = [
    "gpt-4.1-nano",   # smallest / cheapest
    "gpt-4.1-mini",   # mid-tier
    "gpt-4.1",        # largest in the 4.1 family
]

anthropic_models = [
    "claude-opus-4-6",
    "claude-sonnet-4-6",
    "claude-haiku-4-5-20251001",
]

openrouter_models = [
    "google/gemini-2.5-flash-preview-05-20",   # latest Gemini 2.5 Flash
    "google/gemini-2.5-pro-preview-06-05",     # latest Gemini 2.5 Pro
    "mistralai/mistral-large-2411",
    "x-ai/grok-3-mini-beta",
]

# ---------------------------------------------------------------------------
# CLI arguments — identical interface to LM4ER_ollama.py / LM4ER_ollamaLarge.py
# ---------------------------------------------------------------------------
parser = argparse.ArgumentParser(description='Run LM4ER experiments with commercial LLM APIs')
parser.add_argument('--prompt_file', type=str,
                    default='../../prompts/benchmark_b/identify_subject_datamodelname_from_list.md',
                    help='Path to the prompt markdown file')
parser.add_argument('--use-subject-list', type=lambda x: bool(int(x)), default=True,
                    help='Include available_subject_datamodelnames_list in prompt (1=True, 0=False)')
parser.add_argument('--target-subject', type=str, default='',
                    help='Optional target subject for translation prompts')
parser.add_argument('--target-datamodelname', type=str, default='',
                    help='Optional target data model name for translation prompts')
parser.add_argument('--target-model-spec-file', type=str, default='',
                    help='Optional path to a target model specification file')
parser.add_argument('--max-samples', type=int, default=0,
                    help='Limit number of sample files (0 = use all)')
parser.add_argument('--provider', type=str, default='all',
                    choices=['openai', 'anthropic', 'openrouter', 'all'],
                    help='Which provider(s) to run (default: all)')
args = parser.parse_args()

use_subject_list = args.use_subject_list
print(f"use_subject_list set to: {use_subject_list}")
print(f"Provider(s): {args.provider}")

target_model_spec = ""
if args.target_model_spec_file:
    with open(args.target_model_spec_file, 'r', encoding='utf-8') as f:
        target_model_spec = f.read()
    print(f"Loaded target model spec from: {args.target_model_spec_file}")

# ---------------------------------------------------------------------------
# Load dataset files
# ---------------------------------------------------------------------------
jsondl_files = sorted(glob.glob("../../data/sdm_samples/benchmark_b_228/*"))
if args.max_samples > 0:
    jsondl_files = jsondl_files[:args.max_samples]
print(f"Using {len(jsondl_files)} JSON-LD files for experimentation.")

# ---------------------------------------------------------------------------
# Load subject / data model names list
# ---------------------------------------------------------------------------
subject_datamodelnames_file = '../../prompts/benchmark_b/subject_datamodelnames.md'
print(f"Using subject datamodel names file: {subject_datamodelnames_file}")
with open(subject_datamodelnames_file, 'r') as f:
    subject_datamodelnames_list = f.read()
print(f"Loaded subject_datamodelnames_list with {len(subject_datamodelnames_list.splitlines())} lines.")

# ---------------------------------------------------------------------------
# Load prompt template
# ---------------------------------------------------------------------------
prompt_file = args.prompt_file
print(f"Using prompt file: {prompt_file}")
with open(prompt_file, 'r', encoding='utf-8') as f:
    prompt_template = f.read()
print(f"Loaded prompt with {len(prompt_template.split())} tokens.")

# ---------------------------------------------------------------------------
# API clients
# ---------------------------------------------------------------------------
openai_client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

anthropic_client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

openrouter_client = openai.OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
)

# ---------------------------------------------------------------------------
# LLM call functions
# ---------------------------------------------------------------------------

# Models that only accept the default temperature (1) — do not pass temperature param
OPENAI_NO_TEMPERATURE = {"gpt-5-2025-08-07", "o3", "o4-mini", "o3-mini", "o1", "o1-mini"}

def ask_openai(prompt, model_name):
    """Call an OpenAI model and return a normalised result dict."""
    start = time.time()
    try:
        kwargs = dict(
            model=model_name,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
        )
        if model_name not in OPENAI_NO_TEMPERATURE:
            kwargs["temperature"] = 0.4
        response = openai_client.chat.completions.create(**kwargs)
        elapsed = time.time() - start
        return {
            "model": model_name,
            "provider": "openai",
            "response": response.choices[0].message.content,
            "finish_reason": response.choices[0].finish_reason,
            "prompt_tokens": response.usage.prompt_tokens,
            "completion_tokens": response.usage.completion_tokens,
            "total_tokens": response.usage.total_tokens,
            "total_duration_s": round(elapsed, 3),
            "error": None,
        }
    except Exception as e:
        return {
            "model": model_name,
            "provider": "openai",
            "response": None,
            "error": str(e),
            "total_duration_s": round(time.time() - start, 3),
        }


def ask_anthropic(prompt, model_name):
    """Call an Anthropic Claude model and return a normalised result dict."""
    start = time.time()
    try:
        response = anthropic_client.messages.create(
            model=model_name,
            max_tokens=1024,
            temperature=0.4,
            messages=[{"role": "user", "content": prompt}],
        )
        elapsed = time.time() - start
        return {
            "model": model_name,
            "provider": "anthropic",
            "response": response.content[0].text,
            "finish_reason": response.stop_reason,
            "prompt_tokens": response.usage.input_tokens,
            "completion_tokens": response.usage.output_tokens,
            "total_tokens": response.usage.input_tokens + response.usage.output_tokens,
            "total_duration_s": round(elapsed, 3),
            "error": None,
        }
    except Exception as e:
        return {
            "model": model_name,
            "provider": "anthropic",
            "response": None,
            "error": str(e),
            "total_duration_s": round(time.time() - start, 3),
        }


def ask_openrouter(prompt, model_name):
    """Call a model via OpenRouter (OpenAI-compatible) and return a normalised result dict."""
    start = time.time()
    try:
        response = openrouter_client.chat.completions.create(
            model=model_name,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.4,
            response_format={"type": "json_object"},
        )
        elapsed = time.time() - start
        return {
            "model": model_name,
            "provider": "openrouter",
            "response": response.choices[0].message.content,
            "finish_reason": response.choices[0].finish_reason,
            "prompt_tokens": response.usage.prompt_tokens,
            "completion_tokens": response.usage.completion_tokens,
            "total_tokens": response.usage.total_tokens,
            "total_duration_s": round(elapsed, 3),
            "error": None,
        }
    except Exception as e:
        return {
            "model": model_name,
            "provider": "openrouter",
            "response": None,
            "error": str(e),
            "total_duration_s": round(time.time() - start, 3),
        }


# ---------------------------------------------------------------------------
# Prompt builder
# ---------------------------------------------------------------------------

def build_prompt(entity_json):
    if use_subject_list:
        kwargs = {
            'entity_json': json.dumps(entity_json, indent=2),
            'subject_datamodelnames_list': subject_datamodelnames_list,
            'target_subject': args.target_subject,
            'target_datamodelname': args.target_datamodelname,
            'target_model_spec': target_model_spec,
        }
    else:
        kwargs = {
            'entity_json': json.dumps(entity_json, indent=2),
            'target_subject': args.target_subject,
            'target_datamodelname': args.target_datamodelname,
            'target_model_spec': target_model_spec,
        }
    return prompt_template.format(**kwargs)


# ---------------------------------------------------------------------------
# Experiment runner  (parallelised per model, sequential across models)
# ---------------------------------------------------------------------------

MAX_WORKERS = 2  # concurrent API calls per model — tune down if rate-limited

def _call_one(ask_fn, model_name, jsonld_file):
    """Worker: load one entity file, call the LLM, return result dict."""
    try:
        with open(jsonld_file, 'r') as f:
            entity_json = json.load(f)
    except json.JSONDecodeError as e:
        return {"model": model_name, "file": jsonld_file, "response": None,
                "error": f"JSON decode error: {e}", "total_duration_s": 0}

    formatted_prompt = build_prompt(entity_json)
    result = ask_fn(prompt=formatted_prompt, model_name=model_name)
    result["file"] = jsonld_file
    result["prompt"] = formatted_prompt
    return result


def run_experiments(model_list, ask_fn):
    """
    Run experiments for a list of models using the given API call function.
    Entities are processed concurrently (MAX_WORKERS threads) per model.

    Args:
        model_list (list): Model name strings
        ask_fn (callable): One of ask_openai / ask_anthropic / ask_openrouter
    """
    all_results = []

    for model in model_list:
        print(f"\nexperimenting with model: {model}  (workers={MAX_WORKERS})")
        model_results = []

        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            futures = {
                executor.submit(_call_one, ask_fn, model, f): f
                for f in jsondl_files
            }
            for future in as_completed(futures):
                result = future.result()
                model_results.append(result)
                all_results.append(result)
                status = "OK" if result.get("error") is None else f"ERR: {result['error'][:60]}"
                print(f"  {result['file'].split('/')[-1]} → {status} ({result.get('total_duration_s','?')}s)")

        # Save per-model intermediate results
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        prompt_name = prompt_file.split('/')[-1].replace('.md', '')
        model_name_clean = model.replace(':', '_').replace('/', '_')
        out_path = f"../../data/results/benchmark_b/workstation/model_results/results_{prompt_name}_{model_name_clean}_{timestamp}.json"
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(model_results, f, ensure_ascii=False, indent=2)
        print(f"  Saved {len(model_results)} results → {out_path}")

    return all_results


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

all_results = []

if args.provider in ("openai", "all"):
    if not os.getenv("OPENAI_API_KEY"):
        print("WARNING: OPENAI_API_KEY not set — skipping OpenAI models")
    else:
        print("\n=== OpenAI models ===")
        all_results += run_experiments(openai_models, ask_openai)

if args.provider in ("anthropic", "all"):
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("WARNING: ANTHROPIC_API_KEY not set — skipping Anthropic models")
    else:
        print("\n=== Anthropic models ===")
        all_results += run_experiments(anthropic_models, ask_anthropic)

if args.provider in ("openrouter", "all"):
    if not os.getenv("OPENROUTER_API_KEY"):
        print("WARNING: OPENROUTER_API_KEY not set — skipping OpenRouter models")
    else:
        print("\n=== OpenRouter models ===")
        all_results += run_experiments(openrouter_models, ask_openrouter)

# Save combined results
timestamp = time.strftime("%Y%m%d_%H%M%S")
prompt_name = prompt_file.split('/')[-1].replace('.md', '')
output_file = f"../../data/results/benchmark_b/workstation/model_results/all_results_{prompt_name}_commercial_{timestamp}.json"
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(all_results, f, ensure_ascii=False, indent=2)
print(f"\nWrote {len(all_results)} total results → {output_file}")
