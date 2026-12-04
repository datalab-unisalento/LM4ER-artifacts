Your task is to identify EXACTLY ONE "datamodelname" and 3 synonyms for a data entity provided in {{entity_json}}. 

# Data Entity:
{entity_json}

# Instructions:
- Identify the ONE BEST matching data model name and 3 synonyms  
- Base your decision on property names, data types, domain semantics, and structural patterns

# Output Requirements:
- Respond ONLY in JSON format
- Do NOT provide any comments or clarifications outside the JSON output
- Do NOT return arrays or multiple objects
- Return exactly one data model name and 3 synonyms

Example JSON output (exactly one answer):
```json
{{
  "datamodelname": "<identified data model name or NA>",
  "synonym_1": "<identified data model name synonym or NA>",
  "synonym_2": "<identified data model name synonym or NA>",
  "synonym_3": "<identified data model name synonym or NA>",
}}
```
