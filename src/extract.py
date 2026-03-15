import json
from ollama import chat

SYSTEM_PROMPT = """You are an AI assistant that extracts structured incident data from firefighter reports.
Given a natural language incident description, extract ALL relevant fields and return ONLY a valid JSON object.
Do not include any explanation, markdown, or text outside the JSON.

Required JSON structure:
{
  "incident_type": "type of incident",
  "date": "MM/DD/YYYY",
  "time": "HH:MM",
  "location": "full address",
  "reporting_officer": "name",
  "assisting_officers": ["name1", "name2"],
  "num_victims": "number",
  "victim_names": ["name1", "name2"],
  "injuries_description": "description",
  "property_damage": "description",
  "narrative": "brief summary"
}

If a field cannot be determined from the text, use null."""


def extract_incident_data(narrative: str) -> dict:
    """Extract structured incident data from a narrative using a single LLM call.
    
    This replaces FireForm's per-field approach (1 API call per field)
    with a single batch extraction prompt.
    """
    response = chat(
        model="mistral",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": narrative}
        ],
        format="json"
    )

    raw = response.message.content.strip()

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        # Retry once with explicit instruction
        retry_response = chat(
            model="mistral",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": narrative},
                {"role": "assistant", "content": raw},
                {"role": "user", "content": "That was not valid JSON. Please return ONLY a valid JSON object."}
            ],
            format="json"
        )
        data = json.loads(retry_response.message.content.strip())

    return data