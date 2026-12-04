import requests
import json
import glob
import time
import argparse
import ollama 

print("\n-----------------------------------------\n")

lm_list = [
    # Qwen 3 Series
    "qwen3:0.6b", "qwen3:1.7b", "qwen3:4b", 
    "qwen3:8b", "qwen3:14b", "qwen3:30b", "qwen3:32b", "qwen3-coder:30b",
    # "qwen3:14b", "qwen3:30b", # 2nd try 

    # Gemma 3 Series
    "gemma3:270m", "gemma3:1b", "gemma3:4b", 
    "gemma3:12b", "gemma3:27b",

    # Cogito Series
    "cogito:3b", 
    "cogito:8b", "cogito:14b", "cogito:32b", "cogito:70b",

    # Llama 4 Series
    "llama4:scout", 
    # "llama4:maverick",
    # "llama4:maverick", # 2nd try # memory problem: model requires more system memory (188.5 GiB) than is available (128.6 GiB) 

    # Ministral 3 Series
    "ministral-3:3b", "ministral-3:8b", "ministral-3:14b"
    #"ministral-3:8b", # 2nd try 
]




##############################################

jsondl_files = glob.glob("../../data/sdm_samples/benchmark_b_228/*")
print(f"Found {len(jsondl_files)} JSON-LD files for experimentation.")
##############################################

##############################################

# # LLM list for testing 
# lm_list = ["qwen2.5:0.5b", "gemma3:270m"]
# thinking_models = ["qwen3:0.6b"]
# # use smaller set for testing
# jsondl_files = jsondl_files[:3]
##############################################

parser = argparse.ArgumentParser(description='Run LM4ER experiments with Ollama models')
parser.add_argument('--prompt_file', type=str, default='../../prompts/benchmark_b/identify_subject_datamodelname_from_list.md', help='Path to the prompt markdown file')
parser.add_argument('--use-subject-list', type=lambda x: bool(int(x)), default=True, help='Include available_subject_datamodelnames_list in prompt formatting (1 for True, 0 for False)')
parser.add_argument('--target-subject', type=str, default='', help='Optional target subject for translation prompts')
parser.add_argument('--target-datamodelname', type=str, default='', help='Optional target data model name for translation prompts')
parser.add_argument('--target-model-spec-file', type=str, default='', help='Optional path to a target model specification file for translation prompts')
args = parser.parse_args()
use_subject_list = args.use_subject_list
print(f"use_subject_list set to: {use_subject_list}")

target_model_spec = ""
if args.target_model_spec_file:
    with open(args.target_model_spec_file, 'r', encoding='utf-8') as spec_file:
        target_model_spec = spec_file.read()
    print(f"Loaded target model spec from: {args.target_model_spec_file}")

##############################################
def count_tokens(text):
    # Simple token count: split by whitespace
    return len(text.split())
##############################################

##############################################
def ask_ollama(prompt, model_name="qwen2.5:0.5b", thinking=False):
    """
    Query an Ollama model with a given prompt.
    
    Args:
        prompt (str): The input prompt for the model
        model_name (str): The name of the Ollama model to use (default: "qwen2.5:0.5b")
        thinking (bool): Enable thinking/reasoning mode if supported (default: False)
    
    Returns:
        str: The model's response
    """
    url = "http://localhost:11434/api/generate"

    """
    Parameters explanation:
    https://github.com/jameschrisa/Ollama_Tuning_Guide/blob/main/docs/core-parameters.md
    
    Temperature Adjustment guidelines:
        Increase (0.8-1.0): For creative writing, brainstorming, or casual conversation
        Decrease (0.1-0.4): For factual responses, code generation, or logical reasoning
    """
    payload = {
        "model": model_name,
        "prompt": prompt,
        "stream": False,
        # "format": "json",  # Output format as JSON
        "options": {
            "temperature": 0.4, # Low temperature for deterministic output
            "num_ctx": 2048,  # Context window size (optional but good to set)
            "batch": 1024,  # Batch size for processing. Higher values generally mean faster generation, up to hardware limits
            "threads": 6,  # Number of CPU threads to use. More threads can improve performance, but only up to a point. 
            # "seed": 42,  # Fixed seed for reproducibility
            # "top_p": 1.0,
            # "top_k": 0,  # Disable top-k sampling
            # "repeat_penalty": 1.0,  # Keep at default
            # "num_predict": -1,  # Or set a specific max token limit
            
        }
    }
    
    if thinking:
        payload["thinking"] = thinking
    if model_name.startswith("qwen"):
        payload["thinking"] = False
    
    try:
        response = requests.post(url, json=payload)
        #print(f"response: {response.text}")
        #print("-----")
        response.raise_for_status()
        result = response.json()
        # return result.get("response", "No response received")
        return result 
    except requests.exceptions.ConnectionError:
        return "Error: Could not connect to Ollama. Make sure it's running on localhost:11434"
    except Exception as e:
        return f"Error: {str(e)}"
        
def ask_ollamaPy(prompt, model_name="qwen2.5:0.5b", thinking=False):
    opts={'temperature': 0.4}
    response = ollama.generate(model=model_name, prompt=prompt, think=thinking, format="json", options=opts)
    return response
    
##############################################

results = []



# Load the subject_datamodelnames_list from file
subject_datamodelnames_file = '../../prompts/benchmark_b/subject_datamodelnames.md'
print(f"Using subject datamodel names file: {subject_datamodelnames_file}")
with open(subject_datamodelnames_file, 'r') as file:
    subject_datamodelnames_list = file.read()
    print(f"Loaded subject_datamodelnames_list with {len(subject_datamodelnames_list.splitlines())} lines.")





# Read prompt markdown 
prompt_file = args.prompt_file
print(f"Using prompt file: {prompt_file}")
with open(prompt_file, 'r', encoding='utf-8') as f:
    prompt = f.read()
    print(f"Loaded prompt with {len(prompt.split())} tokens.")






##############################################

def run_experiments(model_list, thinking=False, model_suffix=""):
    """
    Run experiments for a list of models.
    
    Args:
        model_list (list): List of model names
        thinking (bool): Whether to enable thinking mode
        model_suffix (str): Suffix to append to model name in results
    """
    for model in model_list:
        model_results = []
        print(f"experimenting with model: {model}")
        # for jsonld_file in jsondl_files[:10]:  # for testing 
        for jsonld_file in jsondl_files:  
            try:
                with open(jsonld_file, 'r') as file:
                    entity_json = json.load(file)
            except json.JSONDecodeError as e:
                print(f"Error decoding JSON from file {jsonld_file}: {e}")
                continue   
            
            # Create the formatted prompt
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
            formatted_prompt = prompt.format(**kwargs)
            
            
            # response = ask_ollama(prompt=formatted_prompt, model_name=model, thinking=thinking)
            response = ask_ollamaPy(prompt=formatted_prompt, model_name=model, thinking=thinking)
            # print(response)
            selected_keys = ['model', 'created_at', 'response', 'done', 'done_reason', 'total_duration', 'load_duration', 'prompt_eval_count', 'prompt_eval_duration', 'eval_count', 'eval_duration']
            try:
                result = {key: response.get(key, None) for key in selected_keys}
                result["file"] = jsonld_file
                result["prompt"] = formatted_prompt
                
            except Exception as e:
                result = {
                    "model": model,
                    "file": jsonld_file,
                    "prompt": formatted_prompt,
                    "response": f"Error processing response: {str(e)}"
                }   
            if model_suffix:
                result["model"] = result["model"] + model_suffix 
            results.append(result)
            model_results.append(result)

        # Save intermediate results for this model
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        prompt_name = prompt_file.split('/')[-1].replace('.md','')
        model_name_clean = model.replace(':', '_')
        model_output_file = f"../../data/results/benchmark_b/workstation/model_results/results_{prompt_name}_{model_name_clean}{model_suffix}_{timestamp}.json"
        with open(model_output_file, "w", encoding="utf-8") as f:
            json.dump(model_results, f, ensure_ascii=False, indent=2)

##############################################

results = []



# Load the subject_datamodelnames_list from file
subject_datamodelnames_file = '../../prompts/benchmark_b/subject_datamodelnames.md'
print(f"Using subject datamodel names file: {subject_datamodelnames_file}")
with open(subject_datamodelnames_file, 'r') as file:
    subject_datamodelnames_list = file.read()
    print(f"Loaded subject_datamodelnames_list with {len(subject_datamodelnames_list.splitlines())} lines.")


# Read prompt markdown 
prompt_file = args.prompt_file
print(f"Using prompt file: {prompt_file}")
with open(prompt_file, 'r', encoding='utf-8') as f:
    prompt = f.read()
    print(f"Loaded prompt with {len(prompt.split())} tokens.")



# Run experiments for regular models
run_experiments(lm_list, thinking=False)

# # Run experiments for thinking models
# run_experiments(thinking_models, thinking=True, model_suffix="_thinking")

##############################################



    

# Save all results to a timestamped JSON file
timestamp = time.strftime("%Y%m%d_%H%M%S")
prompt_name = prompt_file.split('/')[-1].replace('.md','')
output_file = f"../../data/results/benchmark_b/workstation/model_results/all_results_{prompt_name}_{timestamp}.json"
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print(f"Wrote {len(results)} results to {output_file}")
