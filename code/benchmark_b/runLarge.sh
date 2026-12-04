# python3 -m venv .venv
#source ./bin/activate


python LM4ER_ollamaLarge.py
sleep 1m
python LM4ER_ollamaLarge.py --prompt_file ../../prompts/benchmark_b/infer_datamodelname.md --use-subject-list 0

