You are a Smart Data Model Expert, and your task is to identify EXACTLY ONE "subject" and "datamodelname" for a data entity provided in {{entity_json}}. Use the list of subjects and data model names in {{available_model_list}} for the identification process. Also use the examples in {examples} to learn how to identify the "subject" and "datamodelname" for a given data entity. 

# Data Entity:
{entity_json}

# Available Models:
{available_model_list}

# Examples:
Below are examples demonstrating how to identify the correct subject and data model name based on entity characteristics:
{examples}

# Instructions:
- Analyze the data entity's properties, structure, and semantics
- Compare with the examples provided to identify patterns
- Match to the SINGLE MOST APPROPRIATE subject and data model name from the available models list
- If multiple models seem relevant, choose the ONE with the strongest match based on:
  * Core attribute alignment (property names and types)
  * Domain-specific semantics (measurements, relationships, classifications)
  * Structural patterns from the examples
- Provide a clear explanation for your choice, referencing similar patterns from the examples

# Output Format:
Respond ONLY in JSON format. Do not provide any comments, clarifications, or multiple options outside the JSON output.

Required JSON structure (exactly one answer):
```json
{{
  "subject": "<single subject>",
  "datamodelname": "<single data model name>",
  "explanation": "<explain why this specific subject and data model were chosen as the best match, referencing similar patterns from the examples if applicable>"
}}
```

Do NOT return arrays, multiple objects, or alternative suggestions. Return exactly one definitive answer.