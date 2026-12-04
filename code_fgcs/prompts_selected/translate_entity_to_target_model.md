Translate the provided source entity into a target entity that conforms to the specified target model.

# Input

## Source entity
{entity_json}

## Target subject and data model
Subject: {target_subject}
Data model name: {target_datamodelname}

## Target specification
{target_model_spec}

# Task

Generate the BEST possible target entity representation for the target model using the source entity as input.

# Translation Rules
- Preserve the meaning of the source entity
- Map source properties to semantically equivalent target properties when possible
- Respect the target specification exactly
- Preserve identifiers, timestamps, and measured values when compatible with the target model
- Normalize values, units, enums, and booleans when required by the target specification
- Do NOT invent unsupported target properties
- Do NOT copy source properties that do not fit the target model
- If a required target property cannot be derived, set it to null and report it as missing
- If a source property cannot be mapped, include it under unmapped_source_properties
- Return JSON only

# Output Format

{
  "target_entity": {
    "id": "...",
    "type": "...",
    "...": "..."
  },
  "property_mappings": [
    {
      "source_property": "sourceField",
      "target_property": "targetField",
      "status": "mapped"
    }
  ],
  "unmapped_source_properties": [
    "sourceFieldName"
  ],
  "missing_required_target_properties": [
    "targetFieldName"
  ]
}
