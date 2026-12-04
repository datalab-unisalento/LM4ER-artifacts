Analyze the provided data entity and identify the SINGLE BEST matching data model name.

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
- Provide exactly one data model name

# Expected JSON Format
{{
  "datamodelname": "PrimaryIdentifiedName"
}}