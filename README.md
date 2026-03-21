# FireForm Extraction Demo

Proof of concept demonstrating improved extraction, validation, and PDF filling for the [FireForm](https://github.com/juanalvv/FireForm) project , built as part of my GSoC 2026 proposal.

[Demo Video](https://drive.google.com/file/d/1rW6yHKacD_yZdJU0L_nQKmAR2kLwP_Lc/view?usp=sharing)

## What This Demonstrates

This POC addresses three critical gaps in the current FireForm codebase:

| Problem in FireForm | Solution in this POC |
|---|---|
| 1 LLM API call per PDF field (slow) | Single batch extraction prompt returning full JSON |
| Zero validation on LLM output | JSON Schema validation with error reporting |
| Positional PDF filling (fragile) | Name-based field matching via configurable mapping |

## How It Works
```
Text Narrative → Ollama/Mistral (single call) → JSON → Schema Validation → PDF Auto-fill
```

1. **Extract**: Sends the incident narrative to Mistral with a structured-output prompt. Returns all fields as JSON in one call.
2. **Validate**: Checks the extracted JSON against a defined schema. Reports missing/invalid fields.
3. **Fill PDF**: Maps JSON keys to PDF field names by name (not position) and fills the form.

## Setup
```bash
# Install Ollama (macOS)
brew install ollama

# Start Ollama and pull Mistral
ollama serve  # in a separate terminal
ollama pull mistral

# Install Python dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage
```bash
# Extract + validate (no PDF)
python3 main.py samples/sample_narrative.txt

# Extract + validate + fill PDF
python3 main.py samples/sample_narrative.txt path/to/template.pdf
```

## Sample Output
```json
{
  "incident_type": "Structure Fire",
  "date": "03/10/2026",
  "time": "14:30",
  "location": "742 Evergreen Terrace",
  "reporting_officer": "Captain Rodriguez",
  "assisting_officers": ["Lieutenant Chen", "Firefighter Alvarez"],
  "num_victims": "2",
  "victim_names": ["Maria Gonzalez", "Diego Gonzalez"],
  "injuries_description": "Minor smoke inhalation (Maria Gonzalez)",
  "property_damage": "Significant damage to the second floor estimated at approximately 80000 dollars",
  "narrative": "Two occupants were rescued, one suffered minor smoke inhalation. The fire originated in the kitchen and spread to the living room. Fire contained within 45 minutes. No firefighter injuries reported."
}
```

## Project Structure
```
├── main.py                  # CLI entry point
├── src/
│   ├── extract.py           # Batch LLM extraction via Ollama
│   ├── validate.py          # JSON Schema validation
│   └── fill_pdf.py          # Name-based PDF filling
├── schema/
│   └── incident_schema.json # Incident data schema
├── samples/
│   └── sample_narrative.txt # Sample firefighter incident report
└── requirements.txt
```

## Context

Built as a proof of concept for my GSoC 2026 proposal targeting the FireForm project under United Nations OICT. FireForm is an open-source "report once, file everywhere" system that helps first responders eliminate redundant paperwork.

## License

MIT
