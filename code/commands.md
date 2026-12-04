
# create py venv 

```bash
python3 -m venv llm4erEnv
```

# run in bg 

```bash
nohup python LM4ER_ollama_prompt1.py > LM4ER_ollama_prompt1.log 2>&1 &
```

```bash
nohup python LM4ER_ollama_prompt2.py > LM4ER_ollama_prompt2.log 2>&1 &
```

# check nvidia 
```bash
nvidia-smi 
```

```bash
source run.sh > $(date +%Y%m%d_%H%M%S).log 2>&1 &
```
# parameters 
https://github.com/jameschrisa/Ollama_Tuning_Guide/blob/main/docs/core-parameters.md 


