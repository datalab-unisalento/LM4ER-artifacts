import requests
import json
import glob
import time
import os
import sys
import subprocess
import argparse
import logging
import datetime

TARGET_MODELS = ["qwen2.5:1.5b"]
NUM_SAMPLES = 100


def setup_logging(log_dir="./logs"):
    os.makedirs(log_dir, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = os.path.join(log_dir, f"beaglebone_run_{timestamp}.log")
    logger = logging.getLogger("beaglebone")
    logger.setLevel(logging.DEBUG)
    fh = logging.FileHandler(log_file)
    fh.setLevel(logging.DEBUG)
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.INFO)
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s",
                                  datefmt="%Y-%m-%d %H:%M:%S")
    fh.setFormatter(formatter)
    ch.setFormatter(formatter)
    logger.addHandler(fh)
    logger.addHandler(ch)
    return logger, log_file


def get_device_info(logger):
    info = {}
    try:
        with open('/proc/device-tree/model') as f:
            info['model'] = f.read().strip().replace('\0', '')
    except Exception:
        info['model'] = 'unknown'
    try:
        result = subprocess.run(['free', '-h'], capture_output=True, text=True)
        info['memory'] = result.stdout
    except Exception:
        info['memory'] = 'unknown'
    try:
        result = subprocess.run(['lscpu'], capture_output=True, text=True)
        info['cpu'] = result.stdout
    except Exception:
        info['cpu'] = 'unknown'
    logger.info(f"Device: {info['model']}")
    logger.info(f"Memory:\n{info.get('memory', 'N/A')}")
    return info


def get_cpu_temp():
    try:
        with open('/sys/class/thermal/thermal_zone0/temp', 'r') as f:
            return int(f.read().strip()) / 1000.0
    except Exception:
        return None


def ask_ollama(prompt, model_name, use_json_format=True, timeout=3600):
    url = "http://localhost:11434/api/generate"
    payload = {
        "model": model_name,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.4,
            "num_ctx": 2048,
        }
    }
    if use_json_format:
        payload["format"] = "json"
    try:
        response = requests.post(url, json=payload, timeout=timeout)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.Timeout:
        return {"error": "timeout", "response": "Request timed out"}
    except requests.exceptions.ConnectionError:
        return {"error": "connection", "response": "Could not connect to Ollama"}
    except Exception as e:
        return {"error": str(e), "response": str(e)}


def save_results(results, output_file):
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='BeagleBone AI-64 edge validation — constrained classification')
    parser.add_argument('--samples-dir', type=str, default='../../data/sdm_samples/benchmark_a_263')
    parser.add_argument('--log-dir', type=str, default='./logs')
    args = parser.parse_args()

    logger, log_file = setup_logging(args.log_dir)
    logger.info("=" * 60)
    logger.info("BeagleBone AI-64 Edge Validation — Constrained Only")
    logger.info("=" * 60)
    logger.info(f"Log file: {os.path.abspath(log_file)}")
    logger.info(f"PID: {os.getpid()}")

    get_device_info(logger)

    try:
        ollama_ver = subprocess.run(['ollama', '--version'], capture_output=True, text=True).stdout.strip()
        logger.info(f"Ollama: {ollama_ver}")
    except Exception:
        logger.warning("Ollama version: unknown")

    logger.info(f"Target models: {TARGET_MODELS}")
    logger.info(f"Samples: {NUM_SAMPLES}")

    jsondl_files = sorted(glob.glob(os.path.join(args.samples_dir, "*")))[:NUM_SAMPLES]
    all_available = len(glob.glob(os.path.join(args.samples_dir, '*')))
    logger.info(f"Samples: {len(jsondl_files)} ({NUM_SAMPLES} of {all_available} total)")

    subject_datamodelnames_file = '../../prompts/benchmark_a/subject_datamodelnames.md'
    with open(subject_datamodelnames_file, 'r') as f:
        subject_datamodelnames_list = f.read()

    prompt_file = '../../prompts/benchmark_a/identify_subject_datamodelname_from_list.md'
    with open(prompt_file, 'r', encoding='utf-8') as f:
        prompt_template = f.read()

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    model = TARGET_MODELS[0]
    model_name_clean = model.replace(':', '_')
    output_file = f"../../data/results/benchmark_a_edge/model_results/beaglebone_constrained_{model_name_clean}_{timestamp}.json"
    progress_file = f"../../data/results/benchmark_a_edge/model_results/beaglebone_constrained_{model_name_clean}_{timestamp}_progress.json"

    all_results = []
    logger.info(f"{'=' * 60}")
    logger.info(f"Mode: constrained | Model: {model}")
    logger.info(f"{'=' * 60}")

    for idx, jsonld_file in enumerate(jsondl_files):
        try:
            with open(jsonld_file, 'r') as f:
                entity_json = json.load(f)
        except json.JSONDecodeError as e:
            logger.error(f"  Error decoding {os.path.basename(jsonld_file)}: {e}")
            continue

        sample_name = os.path.basename(jsonld_file)
        kwargs = {
            'entity_json': json.dumps(entity_json, indent=2),
            'subject_datamodelnames_list': subject_datamodelnames_list,
            'target_subject': '',
            'target_datamodelname': '',
            'target_model_spec': ''
        }
        formatted_prompt = prompt_template.format(**kwargs)

        temp_before = get_cpu_temp()
        start_time = time.time()
        response = ask_ollama(prompt=formatted_prompt, model_name=model,
                              use_json_format=True, timeout=3600)
        wall_time = time.time() - start_time
        temp_after = get_cpu_temp()

        selected_keys = ['model', 'created_at', 'response', 'done', 'done_reason',
                         'total_duration', 'load_duration', 'prompt_eval_count',
                         'prompt_eval_duration', 'eval_count', 'eval_duration']
        try:
            result = {key: response.get(key, None) for key in selected_keys}
            result["file"] = jsonld_file
            result["wall_time_s"] = round(wall_time, 3)
            result["temp_c_before"] = temp_before
            result["temp_c_after"] = temp_after
        except Exception as e:
            result = {
                "model": model,
                "file": jsonld_file,
                "response": f"Error: {str(e)}",
                "wall_time_s": round(wall_time, 3),
                "temp_c_before": temp_before,
                "temp_c_after": temp_after,
            }

        all_results.append(result)

        total_dur = result.get('total_duration')
        total_s = total_dur / 1e9 if total_dur else None
        total_str = f"{total_s:.1f}" if total_s else "N/A"
        temp_str = f", temp: {temp_before}->{temp_after}C" if temp_before else ""
        logger.info(f"  [{idx + 1}/{len(jsondl_files)}] {sample_name}: "
                    f"wall={wall_time:.1f}s, total={total_str}s{temp_str}")

        save_results(all_results, progress_file)

    save_results(all_results, output_file)
    logger.info(f"Saved {len(all_results)} results to {output_file}")
    logger.info("Done!")
