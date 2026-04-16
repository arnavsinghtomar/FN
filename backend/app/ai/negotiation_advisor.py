import json
import httpx
from app.config import get_settings

settings = get_settings()

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "google/gemini-2.0-flash-001"

RISK_ANALYSIS_PROMPT = """You are an AI contract risk analyst for a B2B services marketplace. Analyze the following proposal terms and compute a risk assessment.

Proposal Terms:
- Price: ${price}
- Timeline: {timeline_days} days
- Payment Terms: {payment_terms}
- Liability Clause: {liability_clause}
- Termination Clause: {termination_clause}
- Special Terms: {special_terms}

Context:
- Service base price: ${service_base_price}
- Buyer's budget range: ${budget_min} - ${budget_max}

Analyze each clause for risk. For each clause, rate risk 1-10 (10 = highest risk) and explain.

Identify specific RED FLAGS — problematic language, missing protections, one-sided terms.

Compute:
1. Overall risk score (0-100)
2. Margin assessment: (proposed_price - estimated_cost) / proposed_price * 100, where estimated_cost ≈ 60% of service base price

Generate a recommendation:
- ACCEPT if risk < 30 AND margin > 15%
- NEGOTIATE if risk 30-60 OR margin 5-15%, include specific counter-suggestions
- ESCALATE if risk > 60 OR margin < 5% OR critical red flags found

Return ONLY valid JSON:
{{
  "risk_score": 0-100,
  "risk_level": "low|medium|high",
  "clause_scores": {{
    "liability": {{"score": 1-10, "explanation": "..."}},
    "payment": {{"score": 1-10, "explanation": "..."}},
    "termination": {{"score": 1-10, "explanation": "..."}},
    "special": {{"score": 1-10, "explanation": "..."}}
  }},
  "red_flags": [
    {{"clause": "which clause", "issue": "what's wrong", "suggestion": "how to fix"}}
  ],
  "margin_score": number,
  "margin_assessment": "highly_profitable|acceptable|thin_margin|below_threshold",
  "recommendation": "ACCEPT|NEGOTIATE|ESCALATE",
  "suggested_actions": ["specific actionable suggestions"],
  "justification": "1-2 sentence explanation of the recommendation"
}}
"""


async def analyze_proposal(
    price: float,
    timeline_days: int,
    payment_terms: str,
    liability_clause: str,
    termination_clause: str,
    special_terms: str | None,
    service_base_price: float,
    budget_min: float | None,
    budget_max: float | None,
) -> dict:
    """Call OpenRouter LLM to analyze proposal terms and produce risk/recommendation."""

    prompt = RISK_ANALYSIS_PROMPT.format(
        price=f"{price:,.0f}",
        timeline_days=timeline_days,
        payment_terms=payment_terms,
        liability_clause=liability_clause,
        termination_clause=termination_clause,
        special_terms=special_terms or "None",
        service_base_price=f"{service_base_price:,.0f}",
        budget_min=f"{budget_min:,.0f}" if budget_min else "Not specified",
        budget_max=f"{budget_max:,.0f}" if budget_max else "Not specified",
    )

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            OPENROUTER_URL,
            headers={
                "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0,
                "max_tokens": 1200,
            },
        )
        response.raise_for_status()
        data = response.json()

    content = data["choices"][0]["message"]["content"].strip()

    # Strip markdown code fences
    if content.startswith("```"):
        content = content.split("\n", 1)[1] if "\n" in content else content[3:]
    if content.endswith("```"):
        content = content[:-3]
    content = content.strip()

    return json.loads(content)
