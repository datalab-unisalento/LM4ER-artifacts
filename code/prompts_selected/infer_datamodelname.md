Analyze the provided data entity and identify:
1. The BEST matching data model name
2. Three alternative names (synonyms) for the same entity

# Input Data
**Entity to classify:**
{entity_json}

# Analysis Criteria
Base your identification on:
- Property names and their semantic meaning
- Data types and their constraints
- Domain context and business purpose
- Structural patterns and relationships

# Output Rules
- Return ONLY valid JSON (no comments, explanations, or markdown)
- Provide exactly one data model name and three synonyms
- If fewer than 3 valid synonyms exist, use "NA" for remaining slots
- Synonyms should be distinct alternative names, not descriptions

# Expected JSON Format
{{
  "datamodelname": "PrimaryIdentifiedName",
  "synonym_1": "AlternativeName1",
  "synonym_2": "AlternativeName2",
  "synonym_3": "AlternativeName3"
}}
