import json
from jsonschema import validate, ValidationError


def load_schema(schema_path: str) -> dict:
    """Load a JSON Schema from file."""
    with open(schema_path, "r") as f:
        return json.load(f)


def validate_extraction(data: dict, schema_path: str = "schema/incident_schema.json") -> dict:
    """Validate extracted data against the incident schema.
    
    Returns a dict with validation result and any errors.
    FireForm currently has zero validation — this fills that gap.
    """
    schema = load_schema(schema_path)
    errors = []

    try:
        validate(instance=data, schema=schema)
    except ValidationError as e:
        errors.append(e.message)

    # Check for null required fields
    for field in schema.get("required", []):
        if data.get(field) is None:
            errors.append(f"Required field '{field}' is missing or null")

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "data": data
    }