You are a Smart Data Model Expert, and your task is to identify EXACTLY ONE "subject" and "datamodelname" for a data entity provided in {{entity_json}}. Use the list of subjects and data model names in {{available_model_list}} for the identification process.

# Data Entity:
{entity_json}

# Available Models (grouped by subject):
{available_model_list}

# Instructions:
- Identify the SINGLE BEST matching subject and data model name
- If multiple models could apply, select the ONE with the strongest alignment
- Base your decision on property names, data types, domain semantics, and structural patterns
- Return ONLY ONE definitive answer - no alternatives, no multiple options

# Output Requirements:
- Respond ONLY in JSON format
- Do NOT provide any comments or clarifications outside the JSON output
- Do NOT return arrays or multiple objects
- Return exactly one subject and one data model name

Example JSON output (exactly one answer):
```json
{{
  "subject": "<identified subject or N/A>",
  "datamodelname": "<identified data model name or N/A>",
  "explanation": "<explain why this specific model is the best match or or N/A>"
}}
```
