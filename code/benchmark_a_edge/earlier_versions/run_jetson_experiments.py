import requests
import json
import glob
import time
import os
import sys

TARGET_MODELS = ["gemma3:4b", "qwen3:4b"]
NUM_SAMPLES = 5

jsondl_files = sorted(glob.glob("../../../data/sdm_samples/benchmark_b_228/*"))[:NUM_SAMPLES]
print(f"Jetson AGX Orin Validation")
print(f"Ollama: {os.popen('ollama --version').read().strip()}")
print(f"Device: {open('/proc/device-tree/model').read().strip()}")
print(f"Samples: {len(jsondl_files)} ({NUM_SAMPLES} of {len(glob.glob('../../../data/sdm_samples/benchmark_b_228/*'))} total)")
print(f"Models: {TARGET_MODELS}")

def ask_ollama(prompt, model_name, use_json_format=True):
    url = "http://localhost:11434/api/generate"
    payload = {
        "model": model_name,
        "prompt": prompt,
        "stream": False,
        "format": "json" if use_json_format else None,
        "options": {
            "temperature": 0.4,
            "num_ctx": 2048,
        }
    }
    if not use_json_format:
        del payload["format"]
    try:
        response = requests.post(url, json=payload, timeout=600)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": str(e)}

subject_datamodelnames_file = '../../../prompts/benchmark_b/subject_datamodelnames.md'
with open(subject_datamodelnames_file, 'r') as file:
    subject_datamodelnames_list = file.read()

# Constrained classification
prompt_file = '../../../prompts/benchmark_b/identify_subject_datamodelname_from_list.md'
with open(prompt_file, 'r', encoding='utf-8') as f:
    prompt_template = f.read()

all_results = []

for model in TARGET_MODELS:
    model_results = []
    use_json = model != "qwen3:4b"  # qwen3:4b has thinking mode issues with format=json
    print(f"\n{'='*60}")
    print(f"Experimenting with model: {model}")
    print(f"use_json_format: {use_json}")
    print(f"{'='*60}")

    for idx, jsonld_file in enumerate(jsondl_files):
        try:
            with open(jsonld_file, 'r') as file:
                entity_json = json.load(file)
        except json.JSONDecodeError as e:
            print(f"  Error decoding {jsonld_file}: {e}")
            continue

        kwargs = {
            'entity_json': json.dumps(entity_json, indent=2),
            'subject_datamodelnames_list': subject_datamodelnames_list,
            'target_subject': '',
            'target_datamodelname': '',
            'target_model_spec': ''
        }
        formatted_prompt = prompt_template.format(**kwargs)

        start_time = time.time()
        response = ask_ollama(prompt=formatted_prompt, model_name=model, use_json_format=use_json)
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
    model_name_clean = model.replace(':', '_')
    model_output_file = f"../../../data/results/benchmark_b/workstation/model_results/jetson_constrained_{model_name_clean}_{timestamp}.json"
    with open(model_output_file, "w", encoding="utf-8") as f:
        json.dump(model_results, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(model_results)} results to {model_output_file}")

timestamp = time.strftime("%Y%m%d_%H%M%S")
output_file = f"../../../data/results/benchmark_b/workstation/model_results/jetson_constrained_all_{timestamp}.json"
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(all_results, f, ensure_ascii=False, indent=2)
print(f"Wrote {len(all_results)} total results to {output_file}")

# Unconstrained classification
print(f"\n{'='*60}")
print(f"Now running unconstrained classification")
print(f"{'='*60}")

prompt_file_unc = '../../../prompts/benchmark_b/infer_datamodelname.md'
with open(prompt_file_unc, 'r', encoding='utf-8') as f:
    prompt_template_unc = f.read()

all_results_unc = []

for model in TARGET_MODELS:
    model_results = []
    use_json = model != "qwen3:4b"
    print(f"\n  Model: {model}")

    for idx, jsonld_file in enumerate(jsondl_files):
        try:
            with open(jsonld_file, 'r') as file:
                entity_json = json.load(file)
        except json.JSONDecodeError as e:
            print(f"  Error decoding {jsonld_file}: {e}")
            continue

        kwargs = {
            'entity_json': json.dumps(entity_json, indent=2),
            'target_subject': '',
            'target_datamodelname': '',
            'target_model_spec': ''
        }
        formatted_prompt = prompt_template_unc.format(**kwargs)

        start_time = time.time()
        response = ask_ollama(prompt=formatted_prompt, model_name=model, use_json_format=use_json)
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

        all_results_unc.append(result)
        model_results.append(result)

        total_dur = result.get('total_duration')
        total_s = total_dur / 1e9 if total_dur else None
        total_str = f"{total_s:.1f}" if total_s else "N/A"
        print(f"    [{idx+1}/{len(jsondl_files)}] {os.path.basename(jsonld_file)}: wall={wall_time:.1f}s, total={total_str}s")

    timestamp = time.strftime("%Y%m%d_%H%M%S")
    model_name_clean = model.replace(':', '_')
    model_output_file = f"../../../data/results/benchmark_b/workstation/model_results/jetson_unconstrained_{model_name_clean}_{timestamp}.json"
    with open(model_output_file, "w", encoding="utf-8") as f:
        json.dump(model_results, f, ensure_ascii=False, indent=2)
    print(f"  Saved {len(model_results)} results to {model_output_file}")

timestamp = time.strftime("%Y%m%d_%H%M%S")
output_file_unc = f"../../../data/results/benchmark_b/workstation/model_results/jetson_unconstrained_all_{timestamp}.json"
with open(output_file_unc, "w", encoding="utf-8") as f:
    json.dump(all_results_unc, f, ensure_ascii=False, indent=2)
print(f"Wrote {len(all_results_unc)} total unconstrained results to {output_file_unc}")

print("\nDone! Jetson validation complete.")
