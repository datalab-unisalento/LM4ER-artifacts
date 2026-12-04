#!/bin/bash
# BeagleBone AI-64 Experiment Runner
# Supports both interactive and nohup/background execution.
#
# Usage:
#   Interactive: bash run_beaglebone.sh
#   Background:  bash run_beaglebone.sh --bg
#   Check status: bash run_beaglebone.sh --status
#   Kill:         bash run_beaglebone.sh --kill

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

STATUS_FILE="./status/experiment_status.json"
PID_FILE="./status/experiment.pid"
LOG_DIR="./logs"
MODEL_RESULTS_DIR="../../../data/results/benchmark_b/workstation/model_results"
SAMPLES_DIR="../../../data/sdm_samples/benchmark_b_228"

mkdir -p "$LOG_DIR" "$MODEL_RESULTS_DIR" ./status

# ---- status command ----
if [ "$1" = "--status" ]; then
    if [ -f "$STATUS_FILE" ]; then
        echo "=== Experiment Status ==="
        cat "$STATUS_FILE" | python3 -m json.tool 2>/dev/null || cat "$STATUS_FILE"
        echo ""
        if [ -f "$PID_FILE" ]; then
            PID=$(cat "$PID_FILE")
            if kill -0 "$PID" 2>/dev/null; then
                echo "Process $PID is RUNNING"
            else
                echo "Process $PID is NOT running (may have finished or crashed)"
            fi
        fi
        echo ""
        echo "Recent log lines:"
        LATEST_LOG=$(ls -t "$LOG_DIR"/beaglebone_run_*.log 2>/dev/null | head -1)
        if [ -n "$LATEST_LOG" ]; then
            tail -20 "$LATEST_LOG"
        fi
    else
        echo "No experiment status found (not started yet or status file deleted)."
    fi
    exit 0
fi

# ---- kill command ----
if [ "$1" = "--kill" ]; then
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        echo "Killing experiment process $PID..."
        kill "$PID" 2>/dev/null && echo "Killed." || echo "Process not found."
        rm -f "$PID_FILE"
        # Update status
        if [ -f "$STATUS_FILE" ]; then
            python3 -c "
import json
with open('$STATUS_FILE') as f:
    s = json.load(f)
s['status'] = 'killed'
s['end_time'] = $(date +%s)
with open('$STATUS_FILE', 'w') as f:
    json.dump(s, f, indent=2)
" 2>/dev/null || true
        fi
    else
        echo "No PID file found. Try: pkill -f run_beaglebone_experiments.py"
    fi
    exit 0
fi

# ---- main setup ----
BG_MODE=false
if [ "$1" = "--bg" ]; then
    BG_MODE=true
fi

echo "============================================"
echo " BeagleBone AI-64 Edge Validation Setup"
echo "============================================"

# 1. Check Ollama is running
if ! pgrep -x "ollama" > /dev/null; then
    echo "[ERROR] Ollama is not running. Start it with: ollama serve"
    exit 1
fi
echo "[OK] Ollama is running"

# 2. Pull models
MODELS=(
    "qwen2.5:1.5b"
)

for model in "${MODELS[@]}"; do
    echo "Pulling $model..."
    ollama pull "$model"
done
echo "[OK] All models pulled"

# 3. Check samples
if [ ! -d "$SAMPLES_DIR" ] || [ -z "$(ls -A "$SAMPLES_DIR" 2>/dev/null)" ]; then
    echo "[WARN] Samples directory '$SAMPLES_DIR' is empty or missing."
    echo "       Copy JSON-LD sample files, e.g.:"
    echo "       cp -r ../LLM4DataModel/LM4EntityResolution/samples/* ../../../data/sdm_samples/benchmark_b_228/"
fi

# 4. Check prompt files
for f in "../../../prompts/benchmark_b/identify_subject_datamodelname_from_list.md" \
         "../../../prompts/benchmark_b/infer_datamodelname.md" \
         "../../../prompts/benchmark_b/subject_datamodelnames.md"; do
    if [ ! -f "$f" ]; then
        echo "[ERROR] Missing prompt file: $f"
        exit 1
    fi
done
echo "[OK] Prompt files found"

echo ""
echo "============================================"
echo " System Information"
echo "============================================"
echo "Device: $(cat /proc/device-tree/model 2>/dev/null | tr -d '\0' || echo 'unknown')"
echo "Kernel: $(uname -r)"
echo "Memory:"
free -h
echo "CPU:"
lscpu 2>/dev/null | grep "Model name\|CPU(s)\|MHz" || true
echo ""

# ---- background execution ----
if [ "$BG_MODE" = true ]; then
    EXPERIMENT_LOG="$LOG_DIR/nohup_$(date +%Y%m%d_%H%M%S).log"

    echo "Starting experiments in BACKGROUND (nohup)..."
    echo "Log file: $(realpath "$EXPERIMENT_LOG")"
    echo "Check status: bash run_beaglebone.sh --status"
    echo "Kill:          bash run_beaglebone.sh --kill"
    echo ""
    echo "You can now disconnect from SSH. The experiment will keep running."
    echo "When you reconnect, use --status to check progress."
    echo ""

    nohup python3 run_beaglebone_experiments.py \
        --mode both \
        --log-dir "$LOG_DIR" \
        --status-dir ./status \
        > "$EXPERIMENT_LOG" 2>&1 &

    EXPERIMENT_PID=$!
    echo "$EXPERIMENT_PID" > "$PID_FILE"
    echo "PID: $EXPERIMENT_PID"

    # Initialize status file
    python3 -c "
import json, time, os
s = {
    'status': 'starting',
    'mode': 'both',
    'start_time': time.time(),
    'pid': $EXPERIMENT_PID,
    'total_inferences': 0,
    'completed_inferences': 0,
    'current_model': '',
    'current_sample': '',
    'errors': [],
    'log_file': '$(realpath "$EXPERIMENT_LOG")',
    'status_command': 'bash run_beaglebone.sh --status',
    'kill_command': 'bash run_beaglebone.sh --kill',
}
os.makedirs('./status', exist_ok=True)
with open('$STATUS_FILE', 'w') as f:
    json.dump(s, f, indent=2)
" 2>/dev/null || true

    disown "$EXPERIMENT_PID"
    exit 0
fi

# ---- foreground execution (interactive) ----
echo "Starting experiments in FOREGROUND..."
echo ""

python3 run_beaglebone_experiments.py \
    --mode both \
    --log-dir "$LOG_DIR" \
    --status-dir ./status

echo ""
echo "============================================"
echo " All experiments complete!"
echo " Results saved to ../../../data/results/benchmark_b/workstation/model_results/"
echo "============================================"
