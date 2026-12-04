Analyze the provided data entity and identify the SINGLE BEST matching subject and data model name from the available options.

# Input Data
**Entity to classify:**
{entity_json}

**Available models (grouped by subject):**
{subject_datamodelnames_list}

# Constraints
- MUST select from the provided available models list ONLY
- Do NOT suggest models not present in {{subject_datamodelnames_list}}
- If no reasonable match exists, return "NA" for both fields
- Never return multiple options, arrays, or invented model names

# Matching Criteria (in order of priority)
- Property name alignment (exact and semantic matches)
- Data type compatibility
- Domain/business context relevance
- Structural / schema pattern similarity

# Decision Rules
- Select the ONE subject and data model with the strongest overall alignment
- Selection MUST exist in {{subject_datamodelnames_list}}
- If no reasonable match exists, return "NA" for both fields
- If multiple models score equally, prefer the one with more exact property name matches
- Never return multiple options or arrays

# Output Format
Return ONLY valid JSON with no additional text, comments, or markdown formatting:

{{
  "subject": "IdentifiedSubject",
  "datamodelname": "IdentifiedModelName"
}}

# Example Outputs

Valid match:
{{
  "subject": "WasteManagement",
  "datamodelname": "WasteContainer"
}}

No match found:
{{
  "subject": "NA",
  "datamodelname": "NA"
}}