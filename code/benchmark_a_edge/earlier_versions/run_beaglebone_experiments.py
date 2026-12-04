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

TARGET_MODELS = [
    "qwen2.5:1.5b",         # 0.99 GB - Pareto-optimal balanced
]

NUM_SAMPLES = 228  # Full dataset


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


def write_status_file(status_dir, status_data):
    os.makedirs(status_dir, exist_ok=True)
    status_file = os.path.join(status_dir, "experiment_status.json")
    with open(status_file, "w") as f:
        json.dump(status_data, f, indent=2)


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


def run_experiment(prompt_file, samples_dir, output_tag, use_subject_list, logger, status_dir):
    jsondl_files = sorted(glob.glob(os.path.join(samples_dir, "*")))[:NUM_SAMPLES]
    all_available = len(glob.glob(os.path.join(samples_dir, '*')))
    logger.info(f"Samples: {len(jsondl_files)} ({NUM_SAMPLES} of {all_available} total)")

    subject_datamodelnames_file = '../../../prompts/benchmark_b/subject_datamodelnames.md'
    if use_subject_list:
        with open(subject_datamodelnames_file, 'r') as f:
            subject_datamodelnames_list = f.read()

    with open(prompt_file, 'r', encoding='utf-8') as f:
        prompt_template = f.read()

    all_results = []
    total_inferences = len(TARGET_MODELS) * len(jsondl_files)
    completed_inferences = 0

    status = {
        "status": "running",
        "mode": output_tag,
        "start_time": time.time(),
        "total_inferences": total_inferences,
        "completed_inferences": 0,
        "current_model": "",
        "current_sample": "",
        "errors": [],
    }
    write_status_file(status_dir, status)

    for model in TARGET_MODELS:
        model_results = []
        use_json = True

        logger.info(f"{'='*60}")
        logger.info(f"Mode: {'Constrained' if use_subject_list else 'Unconstrained'} | Model: {model}")
        logger.info(f"{'='*60}")

        status["current_model"] = model
        write_status_file(status_dir, status)

        for idx, jsonld_file in enumerate(jsondl_files):
            try:
                with open(jsonld_file, 'r') as f:
                    entity_json = json.load(f)
            except json.JSONDecodeError as e:
                logger.error(f"  Error decoding {os.path.basename(jsonld_file)}: {e}")
                status["errors"].append(str(e))
                continue

            sample_name = os.path.basename(jsonld_file)
            status["current_sample"] = sample_name
            write_status_file(status_dir, status)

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

            temp_before = get_cpu_temp()
            mem_before = os.popen("free -g | grep Mem | awk '{print $3}'").read().strip()

            start_time = time.time()
            response = ask_ollama(prompt=formatted_prompt, model_name=model,
                                  use_json_format=use_json, timeout=3600)
            wall_time = time.time() - start_time

            temp_after = get_cpu_temp()
            mem_after = os.popen("free -g | grep Mem | awk '{print $3}'").read().strip()

            selected_keys = ['model', 'created_at', 'response', 'done', 'done_reason',
                            'total_duration', 'load_duration', 'prompt_eval_count',
                            'prompt_eval_duration', 'eval_count', 'eval_duration']
            try:
                result = {key: response.get(key, None) for key in selected_keys}
                result["file"] = jsonld_file
                result["wall_time_s"] = round(wall_time, 3)
                result["temp_c_before"] = temp_before
                result["temp_c_after"] = temp_after
                result["mem_used_gb_before"] = mem_before
                result["mem_used_gb_after"] = mem_after
            except Exception as e:
                result = {
                    "model": model,
                    "file": jsonld_file,
                    "response": f"Error: {str(e)}",
                    "wall_time_s": wall_time,
                    "temp_c_before": temp_before,
                    "temp_c_after": temp_after,
                }

            all_results.append(result)
            model_results.append(result)
            completed_inferences += 1

            total_dur = result.get('total_duration')
            total_s = total_dur / 1e9 if total_dur else None
            total_str = f"{total_s:.1f}" if total_s else "N/A"
            temp_str = f", temp: {temp_before}->{temp_after}C" if temp_before else ""
            logger.info(f"  [{idx+1}/{len(jsondl_files)}] {sample_name}: "
                        f"wall={wall_time:.1f}s, total={total_str}s{temp_str}")

            status["completed_inferences"] = completed_inferences
            write_status_file(status_dir, status)

        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        model_name_clean = model.replace(':', '_')
        model_output_file = f"../../../data/results/benchmark_b/workstation/model_results/beaglebone_{output_tag}_{model_name_clean}_{timestamp}.json"
        with open(model_output_file, "w", encoding="utf-8") as f:
            json.dump(model_results, f, ensure_ascii=False, indent=2)
        logger.info(f"Saved {len(model_results)} results to {model_output_file}")

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    all_output_file = f"../../../data/results/benchmark_b/workstation/model_results/beaglebone_{output_tag}_all_{timestamp}.json"
    with open(all_output_file, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)
    logger.info(f"Wrote {len(all_results)} total results to {all_output_file}")

    status["status"] = "completed"
    status["end_time"] = time.time()
    status["elapsed_hours"] = round((time.time() - status["start_time"]) / 3600, 2)
    write_status_file(status_dir, status)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='BeagleBone AI-64 edge validation experiments')
    parser.add_argument('--samples-dir', type=str, default='../../../data/sdm_samples/benchmark_b_228',
                        help='Directory containing JSON-LD sample files')
    parser.add_argument('--mode', type=str, choices=['constrained', 'unconstrained', 'both'],
                        default='both', help='Classification mode to run')
    parser.add_argument('--log-dir', type=str, default='./logs',
                        help='Directory for log files (used with nohup)')
    parser.add_argument('--status-dir', type=str, default='./status',
                        help='Directory for status tracking (used with nohup)')
    args = parser.parse_args()

    logger, log_file = setup_logging(args.log_dir)
    logger.info("="*60)
    logger.info("BeagleBone AI-64 Edge Validation - Background Run")
    logger.info("="*60)
    logger.info(f"Log file: {os.path.abspath(log_file)}")
    logger.info(f"PID: {os.getpid()}")

    # Log system info
    info = get_device_info(logger)

    try:
        ollama_ver = os.popen('ollama --version').read().strip()
        logger.info(f"Ollama: {ollama_ver}")
    except Exception:
        logger.warning("Ollama version: unknown")

    logger.info(f"Target models: {TARGET_MODELS}")
    logger.info(f"Samples per model: {NUM_SAMPLES}")

    status_dir = os.path.abspath(args.status_dir)

    modes = []
    if args.mode == 'constrained' or args.mode == 'both':
        modes.append(('constrained', True))
    if args.mode == 'unconstrained' or args.mode == 'both':
        modes.append(('unconstrained', False))

    for mode_name, use_subject_list in modes:
        if mode_name == 'constrained':
            prompt_file = '../../../prompts/benchmark_b/identify_subject_datamodelname_from_list.md'
        else:
            prompt_file = '../../../prompts/benchmark_b/infer_datamodelname.md'

        run_experiment(prompt_file, args.samples_dir, mode_name, use_subject_list,
                       logger, status_dir)

    logger.info(f"\n{'='*60}")
    logger.info("All experiments complete!")
    logger.info(f"Results saved to ../../../data/results/benchmark_b/workstation/model_results/")
    logger.info(f"Full log: {os.path.abspath(log_file)}")
    logger.info(f"{'='*60}")
