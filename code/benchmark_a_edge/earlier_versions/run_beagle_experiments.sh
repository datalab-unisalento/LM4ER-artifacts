#!/usr/bin/env bash
set -e

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
LOG_DIR="."
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

cd "$SCRIPT_DIR"

echo "========================================"
echo " BeagleBone AI-64 Experiments"
echo " Timestamp: $TIMESTAMP"
echo "========================================"

# 1. Ensure models are pulled
echo ""
echo "Pulling models..."
ollama pull qwen2.5:1.5b
ollama pull qwen2.5-coder:3b

# 2. Find Ollama PID for system monitoring
OLLAMA_PID=$(pgrep -f "ollama serve" | head -1)
if [ -z "$OLLAMA_PID" ]; then
    OLLAMA_PID=$(pgrep -f "ollama" | head -1)
fi
echo "Ollama PID: ${OLLAMA_PID:-not found}"

# 3. Start system monitor in background
MONITOR_FILE="../../../data/results/benchmark_b/workstation/model_results/beagle_system_metrics_${TIMESTAMP}.json"
echo "Starting system monitor -> $MONITOR_FILE"
if [ -n "$OLLAMA_PID" ]; then
    nohup python monitor_system.py "$MONITOR_FILE" 10 --pid="$OLLAMA_PID" \
        > "../../../data/results/benchmark_b/workstation/model_results/beagle_monitor_${TIMESTAMP}.log" 2>&1 &
else
    nohup python monitor_system.py "$MONITOR_FILE" 10 \
        > "../../../data/results/benchmark_b/workstation/model_results/beagle_monitor_${TIMESTAMP}.log" 2>&1 &
fi
MONITOR_PID=$!
echo "Monitor PID: $MONITOR_PID"

# 4. Constrained classification
echo ""
echo "=== Running Constrained Classification ==="
nohup python run_beagle_experiments.py \
    --prompt_file ../../../prompts/benchmark_b/identify_subject_datamodelname_from_list.md \
    > "${LOG_DIR}/beagle_constrained_${TIMESTAMP}.log" 2>&1

CONSTRAINED_EXIT=$?
echo "Constrained exit code: $CONSTRAINED_EXIT"

# 5. Small pause between runs
sleep 60

# 6. Unconstrained classification
echo ""
echo "=== Running Unconstrained Classification ==="
nohup python run_beagle_experiments.py \
    --prompt_file ../../../prompts/benchmark_b/infer_datamodelname.md \
    --use-subject-list 0 \
    > "${LOG_DIR}/beagle_unconstrained_${TIMESTAMP}.log" 2>&1

UNCONSTRAINED_EXIT=$?
echo "Unconstrained exit code: $UNCONSTRAINED_EXIT"

# 7. Stop monitor
echo ""
echo "Stopping system monitor (PID $MONITOR_PID)..."
kill "$MONITOR_PID" 2>/dev/null || true

echo ""
echo "========================================"
echo " Experiments Complete!"
echo " Constrained log:   beagle_constrained_${TIMESTAMP}.log"
echo " Unconstrained log: beagle_unconstrained_${TIMESTAMP}.log"
echo " System metrics:    $MONITOR_FILE"
echo " Output files:      ../../../data/results/benchmark_b/workstation/model_results/beagle_*"
echo "========================================"
