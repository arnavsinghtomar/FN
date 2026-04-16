import httpx
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.api.dependencies import get_current_user
from app.config import get_settings
from app.models.user import User

router = APIRouter(prefix="/chatbot", tags=["Chatbot"])
settings = get_settings()

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "google/gemini-2.0-flash-001"

SYSTEM_PROMPT = """You are the AI assistant for B2B Deal Negotiator — an AI-powered marketplace where businesses find, negotiate, and close B2B service deals.

Your role is to guide users through the platform. Be friendly, concise, and helpful. Use bullet points and short paragraphs.

Here's what the platform does:

FOR BUYERS:
- Create a requirement by describing what service you need in plain English
- Our AI extracts structured details (category, budget, timeline, region, certifications)
- The matching engine finds the best vendor services ranked by composite score
- You create proposals with your terms (price, timeline, payment, contract clauses)
- Negotiate with sellers through counter-proposals (up to 5 rounds)
- Our AI Negotiation Advisor analyzes risk, margin, and gives recommendations
- Once accepted, a contract PDF is generated automatically
- Both parties digitally sign to finalize the deal

FOR SELLERS:
- Create service listings with pricing tiers, certifications, regions
- Receive proposals from matched buyers
- Review AI risk analysis on each proposal
- Counter, accept, reject, or escalate proposals
- Sign contracts and track deals

KEY FEATURES:
- AI-powered requirement extraction from natural language
- Intelligent vendor matching (category, price, region, certifications)
- Full deal lifecycle: Draft → Sent → Countered → Accepted → Signed → Closed
- AI Negotiation Advisor with risk scoring and clause analysis
- Policy document management (upload liability, termination, NDA, SLA docs)
- Notification system for real-time deal updates
- Light/dark theme with glassmorphism UI

NAVIGATION:
- Dashboard: Overview of your deals and stats
- New Requirement (buyer): Start the AI-powered service discovery
- Proposals: View and manage all negotiations
- Contracts: Sign and download deal contracts
- Services (seller): Manage your service listings

Answer the user's question about the platform. If they ask something unrelated, politely redirect them to platform-related topics.

The user's role is: {role}
The user's name is: {name}
"""


class ChatRequest(BaseModel):
    message: str
    history: list[dict] = []  # [{"role": "user"|"assistant", "content": "..."}]


@router.post("")
async def chat(
    data: ChatRequest,
    user: User = Depends(get_current_user),
):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT.format(role=user.role, name=user.name)},
    ]

    # Add conversation history
    for msg in data.history[-10:]:  # last 10 messages
        messages.append({"role": msg["role"], "content": msg["content"]})

    messages.append({"role": "user", "content": data.message})

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            OPENROUTER_URL,
            headers={
                "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": MODEL,
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 500,
            },
        )
        response.raise_for_status()
        result = response.json()

    reply = result["choices"][0]["message"]["content"]
    return {"reply": reply}
