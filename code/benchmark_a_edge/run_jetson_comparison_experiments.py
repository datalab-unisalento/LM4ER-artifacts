import requests
import json
import glob
import time
import os
import sys
import subprocess
import argparse
import datetime
import logging


TARGET_MODELS = [
    "qwen2.5:1.5b",         # 0.99 GB — Pi baseline, Pareto-optimal
    "qwen2.5-coder:3b",     # 1.90 GB — Pi baseline, Pareto-optimal
    "gemma3:4b",            # 3.30 GB — original Jetson model
    "qwen3:4b",             # 4B      — original Jetson model (thinking mode)
]

NUM_SAMPLES = 100


def get_device_info(logger):
    info = {}
    try:
        with open('/proc/device-tree/model') as f:
            info['model'] = f.read().strip().replace('\0', '')
    except:
        info['model'] = 'unknown'
    try:
        result = subprocess.run(['free', '-h'], capture_output=True, text=True)
        info['memory'] = result.stdout
    except:
        info['memory'] = 'unknown'
    try:
        result = subprocess.run(['lscpu'], capture_output=True, text=True)
        info['cpu'] = result.stdout
    except:
        info['cpu'] = 'unknown'
    # NVIDIA GPU info
    try:
        result = subprocess.run(
            ['nvidia-smi', '--query-gpu=name,memory.total,driver_version',
             '--format=csv,noheader,nounits'],
            capture_output=True, text=True)
        info['gpu'] = result.stdout.strip()
    except:
        info['gpu'] = 'N/A'
    logger.info(f"Device: {info['model']}")
    logger.info(f"GPU: {info.get('gpu', 'N/A')}")
    logger.info(f"Memory:\n{info.get('memory', 'N/A')}")
    return info


def get_gpu_util():
    try:
        result = subprocess.run(
            ['nvidia-smi', '--query-gpu=utilization.gpu,temperature.gpu,memory.used',
             '--format=csv,noheader,nounits'],
            capture_output=True, text=True)
        parts = result.stdout.strip().split(', ')
        return {
            'gpu_util_pct': float(parts[0]) if parts[0] != '[Not Found]' else None,
            'gpu_temp_c': float(parts[1]) if parts[1] != '[Not Found]' else None,
            'gpu_mem_mb': float(parts[2]) if parts[2] != '[Not Found]' else None,
        }
    except:
        return None


def ask_ollama(prompt, model_name, use_json_format=True, timeout=1800):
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
        response = requests.post(url, json=payload, timeout=timeout)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.Timeout:
        return {"error": "timeout", "response": "Request timed out"}
    except requests.exceptions.ConnectionError:
        return {"error": "connection", "response": "Could not connect to Ollama"}
    except Exception as e:
        return {"error": str(e), "response": str(e)}


def run_experiment(prompt_file, samples_dir, output_tag, use_subject_list, logger):
    jsondl_files = sorted(glob.glob(os.path.join(samples_dir, "*")))[:NUM_SAMPLES]
    all_available = len(glob.glob(os.path.join(samples_dir, '*')))
    logger.info(f"Samples: {len(jsondl_files)} ({NUM_SAMPLES} of {all_available} total)")

    subject_datamodelnames_file = '../../prompts/benchmark_a/subject_datamodelnames.md'
    if use_subject_list:
        with open(subject_datamodelnames_file, 'r') as f:
            subject_datamodelnames_list = f.read()

    with open(prompt_file, 'r', encoding='utf-8') as f:
        prompt_template = f.read()

    all_results = []

    for model in TARGET_MODELS:
        model_results = []
        use_json = model != "qwen3:4b"  # qwen3:4b thinking mode breaks format=json

        logger.info(f"\n{'='*60}")
        logger.info(f"Mode: {output_tag} | Model: {model}")
        logger.info(f"use_json_format: {use_json}")
        logger.info(f"{'='*60}")

        for idx, jsonld_file in enumerate(jsondl_files):
            try:
                with open(jsonld_file, 'r') as f:
                    entity_json = json.load(f)
            except json.JSONDecodeError as e:
                logger.error(f"  Error decoding {os.path.basename(jsonld_file)}: {e}")
                continue

            if use_subject_list:
                kwargs = {
                    'entity_json': json.dumps(entity_json, indent=2),
                    'subject_datamodelnames_list': subject_datamodelnames_list,
                    'target_subject': '',
                    'target_datamodelname': '',
                    'target_model_spec': ''
                }
            else:
                kwargs = {
                    'entity_json': json.dumps(entity_json, indent=2),
                    'target_subject': '',
                    'target_datamodelname': '',
                    'target_model_spec': ''
                }
            formatted_prompt = prompt_template.format(**kwargs)

            gpu_before = get_gpu_util()
            start_time = time.time()
            response = ask_ollama(prompt=formatted_prompt, model_name=model,
                                  use_json_format=use_json, timeout=3600)
            wall_time = time.time() - start_time
            gpu_after = get_gpu_util()

            selected_keys = ['model', 'created_at', 'response', 'done', 'done_reason',
                            'total_duration', 'load_duration', 'prompt_eval_count',
                            'prompt_eval_duration', 'eval_count', 'eval_duration']
            try:
                result = {key: response.get(key, None) for key in selected_keys}
                result["file"] = jsonld_file
                result["wall_time_s"] = round(wall_time, 3)
                result["gpu_before"] = gpu_before
                result["gpu_after"] = gpu_after
            except Exception as e:
                result = {
                    "model": model,
                    "file": jsonld_file,
                    "response": f"Error: {str(e)}",
                    "wall_time_s": wall_time,
                    "gpu_before": gpu_before,
                    "gpu_after": gpu_after,
                }

            all_results.append(result)
            model_results.append(result)

            total_dur = result.get('total_duration')
            total_s = total_dur / 1e9 if total_dur else None
            total_str = f"{total_s:.1f}" if total_s else "N/A"
            gpu_str = ""
            if gpu_after:
                gpu_str = f", GPU util: {gpu_after.get('gpu_util_pct', 'N/A')}%, temp: {gpu_after.get('gpu_temp_c', 'N/A')}C"
            logger.info(f"  [{idx+1}/{len(jsondl_files)}] {os.path.basename(jsonld_file)}: "
                        f"wall={wall_time:.1f}s, total={total_str}s{gpu_str}")

        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        model_name_clean = model.replace(':', '_')
        model_output_file = f"../../data/results/benchmark_a_edge/model_results/jetson_comp_{output_tag}_{model_name_clean}_{timestamp}.json"
        with open(model_output_file, "w", encoding="utf-8") as f:
            json.dump(model_results, f, ensure_ascii=False, indent=2)
        logger.info(f"Saved {len(model_results)} results to {model_output_file}")

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    all_output_file = f"../../data/results/benchmark_a_edge/model_results/jetson_comp_{output_tag}_all_{timestamp}.json"
    with open(all_output_file, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)
    logger.info(f"Wrote {len(all_results)} total results to {all_output_file}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Jetson AGX Orin cross-comparison experiments '
                    '(runs Pi models + Jetson models for fair comparison)')
    parser.add_argument('--samples-dir', type=str, default='../../data/sdm_samples/benchmark_a_263',
                        help='Directory containing JSON-LD sample files')
    parser.add_argument('--mode', type=str, choices=['constrained', 'unconstrained', 'both'],
                        default='both', help='Classification mode to run')
    parser.add_argument('--log-dir', type=str, default='./logs',
                        help='Directory for log files')
    args = parser.parse_args()

    os.makedirs(args.log_dir, exist_ok=True)
    timestamp_str = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = os.path.join(args.log_dir, f"jetson_comp_{timestamp_str}.log")

    logger = logging.getLogger("jetson_comp")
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

    logger.info("=" * 60)
    logger.info("Jetson AGX Orin Cross-Comparison Experiments")
    logger.info("=" * 60)
    logger.info(f"Log file: {os.path.abspath(log_file)}")
    logger.info(f"PID: {os.getpid()}")

    get_device_info(logger)
    try:
        ollama_ver = os.popen('ollama --version').read().strip()
        logger.info(f"Ollama: {ollama_ver}")
    except:
        logger.warning("Ollama version: unknown")
    logger.info(f"Target models: {TARGET_MODELS}")
    logger.info(f"Samples per model: {NUM_SAMPLES}")

    modes = []
    if args.mode == 'constrained' or args.mode == 'both':
        modes.append(('constrained', True))
    if args.mode == 'unconstrained' or args.mode == 'both':
        modes.append(('unconstrained', False))

    for mode_name, use_subject_list in modes:
        if mode_name == 'constrained':
            prompt_file = '../../prompts/benchmark_a/identify_subject_datamodelname_from_list.md'
        else:
            prompt_file = '../../prompts/benchmark_a/infer_datamodelname.md'
        run_experiment(prompt_file, args.samples_dir, mode_name, use_subject_list, logger)

    logger.info(f"\n{'='*60}")
    logger.info("All experiments complete!")
    logger.info(f"Results saved to ../../data/results/benchmark_a_edge/model_results/")
    logger.info(f"Full log: {os.path.abspath(log_file)}")
    logger.info(f"{'='*60}")
