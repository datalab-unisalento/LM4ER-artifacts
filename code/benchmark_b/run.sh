# python3 -m venv .venv
#source ./bin/activate


python LM4ER_ollama.py
sleep 1m
python LM4ER_ollama.py --prompt_file ../../prompts/benchmark_b/infer_datamodelname.md --use-subject-list 0

