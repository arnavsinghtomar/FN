import json
import httpx
from app.config import get_settings

settings = get_settings()

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "google/gemini-2.0-flash-001"

EXTRACTION_PROMPT = """You are an AI assistant for a B2B services marketplace. A buyer has described their service requirement in natural language. Extract structured fields from their description.

Extract the following fields. If a field cannot be determined, set it to null. Be precise.

- category: The broad service category (e.g., "Cloud Services", "IT Consulting", "Marketing", "Security", "Data Analytics", "HR Services")
- subcategory: More specific (e.g., "Cloud Migration", "Security Audit", "SEO Optimization")
- budget_min: Minimum budget as a number (null if not mentioned)
- budget_max: Maximum budget as a number (null if not mentioned)
- currency: Currency code (default "USD")
- timeline_days: Number of days for completion (null if not mentioned)
- geographic_constraint: Region/country requirement (null if none)
- quality_expectations: Any quality standards, SLAs, certifications mentioned
- compliance_requirements: Array of compliance standards (e.g., ["SOC2", "GDPR", "ISO27001"])
- scale_description: Size/scope of work
- priority: "high", "medium", or "low" (infer from urgency cues, default "medium")

For EACH field, also provide a confidence score from 0.0 to 1.0.

Return ONLY valid JSON in this exact format:
{
  "extracted": {
    "category": "string or null",
    "subcategory": "string or null",
    "budget_min": number or null,
    "budget_max": number or null,
    "currency": "string",
    "timeline_days": number or null,
    "geographic_constraint": "string or null",
    "quality_expectations": "string or null",
    "compliance_requirements": ["string"] or [],
    "scale_description": "string or null",
    "priority": "high|medium|low"
  },
  "confidence_scores": {
    "category": 0.0-1.0,
    "subcategory": 0.0-1.0,
    "budget_min": 0.0-1.0,
    "budget_max": 0.0-1.0,
    "timeline_days": 0.0-1.0,
    "geographic_constraint": 0.0-1.0,
    "quality_expectations": 0.0-1.0,
    "compliance_requirements": 0.0-1.0,
    "scale_description": 0.0-1.0,
    "priority": 0.0-1.0
  },
  "clarifying_questions": ["string"]
}

If any critical field is ambiguous or missing, include 1-3 clarifying questions in the array. If everything is clear, return an empty array.

Buyer's requirement:
"""


async def extract_requirement(raw_text: str) -> dict:
    """Call OpenRouter LLM to extract structured fields from buyer's natural language input."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            OPENROUTER_URL,
            headers={
                "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": MODEL,
                "messages": [
                    {"role": "user", "content": EXTRACTION_PROMPT + raw_text}
                ],
                "temperature": 0,
                "max_tokens": 1000,
            },
        )
        response.raise_for_status()
        data = response.json()

    content = data["choices"][0]["message"]["content"]

    # Strip markdown code fences if present
    content = content.strip()
    if content.startswith("```"):
        content = content.split("\n", 1)[1] if "\n" in content else content[3:]
    if content.endswith("```"):
        content = content[:-3]
    content = content.strip()

    return json.loads(content)
