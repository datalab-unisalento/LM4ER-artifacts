Translate the provided source entity into a target entity that conforms to the specified Smart Data Model.

# Input

## Source entity
{entity_json}

## Target Smart Data Model
Subject: {target_subject}
Data model name: {target_datamodelname}

## Target specification
{target_model_spec}

# Task

Generate the best possible target entity in valid JSON format using the source entity and the target Smart Data Model specification.

# Smart Data Models Rules
- Preserve the meaning of the source entity.
- Use only properties allowed by the target Smart Data Model specification.
- Include all required target properties when they can be derived from the source entity.
- If a required target property cannot be derived, set it to null and include it in `missing_required_target_properties`.
- Preserve identifiers, timestamps, geospatial values, measurements, and relationships when compatible with the target model.
- Normalize values, units, enums, booleans, and date-time fields to the target format when needed.
- Respect the expected Smart Data Models / NGSI-style entity structure, especially `id`, `type`, and structured attributes when required by the specification.
- Do not invent unsupported properties.
- Do not copy irrelevant source fields into the target entity.
- If a source property cannot be mapped, include it in `unmapped_source_properties`.
- Return JSON only. Do not add markdown, explanations, or comments.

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
