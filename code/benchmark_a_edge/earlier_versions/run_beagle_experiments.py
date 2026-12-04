import requests
import json
import glob
import time
import argparse
import os
import sys

TARGET_MODELS = ["qwen2.5:1.5b", "qwen2.5-coder:3b"]

jsondl_files = sorted(glob.glob("../../../data/sdm_samples/benchmark_b_228/*"))
print(f"BeagleBone AI-64 Validation")
print(f"Ollama: {os.popen('ollama --version 2>/dev/null').read().strip() or 'unknown'}")
try:
    print(f"Device: {open('/proc/device-tree/model').read().strip()}")
except:
    print(f"Device: BeagleBone AI-64 (detected via /proc/cpuinfo)")
    print(f"CPU: {os.popen('grep \"model name\" /proc/cpuinfo | head -1').read().strip()}")
print(f"RAM: {os.popen('free -h | grep Mem').read().strip()}")
print(f"Found {len(jsondl_files)} JSON-LD files for experimentation.")
print(f"Models: {TARGET_MODELS}")

parser = argparse.ArgumentParser(description='Run BeagleBone AI-64 validation experiments')
parser.add_argument('--prompt_file', type=str, default='../../../prompts/benchmark_b/identify_subject_datamodelname_from_list.md')
parser.add_argument('--use-subject-list', type=lambda x: bool(int(x)), default=True)
parser.add_argument('--target-subject', type=str, default='')
parser.add_argument('--target-datamodelname', type=str, default='')
parser.add_argument('--target-model-spec-file', type=str, default='')
args = parser.parse_args()
use_subject_list = args.use_subject_list
print(f"use_subject_list set to: {use_subject_list}")

target_model_spec = ""
if args.target_model_spec_file:
    with open(args.target_model_spec_file, 'r', encoding='utf-8') as spec_file:
        target_model_spec = spec_file.read()

def ask_ollama(prompt, model_name="qwen2.5:0.5b"):
    url = "http://localhost:11434/api/generate"
    payload = {
        "model": model_name,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {
            "temperature": 0.4,
            "num_ctx": 2048,
            "batch": 1024,
            "threads": 6,
        }
    }
    try:
        response = requests.post(url, json=payload, timeout=3600)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError:
        return {"error": "Could not connect to Ollama"}
    except Exception as e:
        return {"error": str(e)}

subject_datamodelnames_file = '../../../prompts/benchmark_b/subject_datamodelnames.md'
with open(subject_datamodelnames_file, 'r') as file:
    subject_datamodelnames_list = file.read()

prompt_file = args.prompt_file
with open(prompt_file, 'r', encoding='utf-8') as f:
    prompt_template = f.read()

all_results = []

for model in TARGET_MODELS:
    model_results = []
    print(f"\n{'='*60}")
    print(f"Experimenting with model: {model}")
    print(f"Number of samples: {len(jsondl_files)}")
    print(f"{'='*60}")

    for idx, jsonld_file in enumerate(jsondl_files):
        try:
            with open(jsonld_file, 'r') as file:
                entity_json = json.load(file)
        except json.JSONDecodeError as e:
            print(f"  Error decoding {jsonld_file}: {e}")
            continue

        if use_subject_list:
            kwargs = {
                'entity_json': json.dumps(entity_json, indent=2),
                'subject_datamodelnames_list': subject_datamodelnames_list,
                'target_subject': args.target_subject,
                'target_datamodelname': args.target_datamodelname,
                'target_model_spec': target_model_spec
            }
        else:
            kwargs = {
                'entity_json': json.dumps(entity_json, indent=2),
                'target_subject': args.target_subject,
                'target_datamodelname': args.target_datamodelname,
                'target_model_spec': target_model_spec
            }
        formatted_prompt = prompt_template.format(**kwargs)

        start_time = time.time()
        response = ask_ollama(prompt=formatted_prompt, model_name=model)
        wall_time = time.time() - start_time

        selected_keys = ['model', 'created_at', 'response', 'done', 'done_reason',
                        'total_duration', 'load_duration', 'prompt_eval_count',
                        'prompt_eval_duration', 'eval_count', 'eval_duration']
        try:
            result = {key: response.get(key, None) for key in selected_keys}
            result["file"] = jsonld_file
            result["wall_time_s"] = round(wall_time, 3)
        except Exception as e:
            result = {
                "model": model,
                "file": jsonld_file,
                "response": f"Error: {str(e)}",
                "wall_time_s": wall_time
            }

        all_results.append(result)
        model_results.append(result)

        total_dur = result.get('total_duration')
        total_s = total_dur / 1e9 if total_dur else None
        total_str = f"{total_s:.1f}" if total_s else "N/A"
        print(f"  [{idx+1}/{len(jsondl_files)}] {os.path.basename(jsonld_file)}: wall={wall_time:.1f}s, total={total_str}s")

    timestamp = time.strftime("%Y%m%d_%H%M%S")
    prompt_name = prompt_file.split('/')[-1].replace('.md','')
    model_name_clean = model.replace(':', '_')
    model_output_file = f"../../../data/results/benchmark_b/workstation/model_results/beagle_{prompt_name}_{model_name_clean}_{timestamp}.json"
    with open(model_output_file, "w", encoding="utf-8") as f:
        json.dump(model_results, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(model_results)} results to {model_output_file}")

timestamp = time.strftime("%Y%m%d_%H%M%S")
prompt_name = prompt_file.split('/')[-1].replace('.md','')
output_file = f"../../../data/results/benchmark_b/workstation/model_results/beagle_all_{prompt_name}_{timestamp}.json"
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(all_results, f, ensure_ascii=False, indent=2)
print(f"Wrote {len(all_results)} total results to {output_file}")
print("Done!")
