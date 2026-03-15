import json
import sys
import os
from src.extract import extract_incident_data
from src.validate import validate_extraction
from src.fill_pdf import fill_pdf, get_pdf_field_names


def main():
    # Load sample narrative
    narrative_path = sys.argv[1] if len(sys.argv) > 1 else "samples/sample_narrative.txt"
    with open(narrative_path, "r") as f:
        narrative = f.read()

    print("=" * 60)
    print("FIREFORM EXTRACTION DEMO")
    print("=" * 60)

    # Step 1: Batch extraction (single LLM call)
    print("\n[1/3] Extracting incident data from narrative...")
    print(f"  Input: {narrative_path}")
    data = extract_incident_data(narrative)
    print(f"  Extracted {len(data)} fields in a single LLM call")
    print(f"  Output:\n{json.dumps(data, indent=2)}")

    # Step 2: Schema validation
    print("\n[2/3] Validating against incident schema...")
    result = validate_extraction(data)
    if result["valid"]:
        print("  Validation PASSED")
    else:
        print("  Validation FAILED:")
        for error in result["errors"]:
            print(f"    - {error}")

    # Step 3: PDF filling (name-based, if a PDF template is provided)
    pdf_path = sys.argv[2] if len(sys.argv) > 2 else None
    if pdf_path and os.path.exists(pdf_path):
        print(f"\n[3/3] Filling PDF: {pdf_path}")

        # Show available fields
        fields = get_pdf_field_names(pdf_path)
        print(f"  PDF has {len(fields)} fillable fields: {fields}")

        # Auto-generate a simple mapping (JSON key -> PDF field name)
        # In production, this would come from a YAML config file
        mapping = {}
        for json_key in data.keys():
            for pdf_field in fields:
                if json_key.lower().replace("_", " ") in pdf_field.lower():
                    mapping[json_key] = pdf_field
                    break

        print(f"  Auto-mapped {len(mapping)} fields: {mapping}")

        output_path = pdf_path.replace(".pdf", "_filled.pdf")
        fill_pdf(pdf_path, data, mapping, output_path)
    else:
        print("\n[3/3] No PDF template provided, skipping fill step")
        print("  Usage: python main.py <narrative.txt> <template.pdf>")

    # Save extracted JSON
    os.makedirs("output", exist_ok=True)
    output_json = "output/extracted_data.json"
    with open(output_json, "w") as f:
        json.dump(data, f, indent=2)
    print(f"\nExtracted JSON saved to: {output_json}")
    print("=" * 60)


if __name__ == "__main__":
    main()