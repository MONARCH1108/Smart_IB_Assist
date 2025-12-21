from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from datetime import datetime, timedelta

# ---- LLM ----
from company_agents.llm.llm import query_gemini

# ---- Memory ----
from company_agents.memory.company_state import (
    create_company_state,
    load_company_state,
    save_company_state,
    update_identity,
    update_financials,
    update_market_data,
    update_news,
)

# ---- Research ----
from company_agents.research.collect_company_profile import (
    get_company_profile_from_wikipedia
)
from company_agents.research.normalize_financial import (
    get_normalized_financials
)
from company_agents.research.collect_market_data import (
    collect_market_data
)
from company_agents.research.collect_news_sentiment import (
    collect_news_sentiment
)

# ---- Query Engines ----
from company_agents.query_engine.pipeline import run_query_pipeline
from company_agents.multi_query_engine.multi_pipeline import (
    run_multi_company_query_pipeline
)

from pathlib import Path
from company_agents.memory.company_state import BASE_PATH
from company_agents.memory.company_state import load_company_state
from company_agents.llm.llm import query_gemini


# =================================================
# App Init
# =================================================
app = FastAPI(
    title="Smart-IB-Assist API",
    version="1.0.0",
    description="Single-endpoint chat API for Smart-IB-Assist"
)


# =================================================
# Utilities
# =================================================
def is_stale(last_updated: str, days: int = 7) -> bool:
    last = datetime.fromisoformat(last_updated)
    return datetime.utcnow() - last > timedelta(days=days)


def run_full_research(company_name: str) -> dict:
    """
    Deterministic Phase-1 research.
    """
    state = create_company_state(company_name)

    update_identity(state, get_company_profile_from_wikipedia(company_name))
    update_financials(state, get_normalized_financials(company_name))
    update_market_data(state, collect_market_data(company_name))
    update_news(state, collect_news_sentiment(company_name))

    save_company_state(state)
    return state


def plan_user_intent(user_input: str) -> str:
    """
    Output MUST be one of:
    CHAT
    COMPANY:<company_name>
    MULTI_COMPANY:<company1>,<company2>,...
    CLARIFY
    """
    prompt = f"""
You are an intent classifier.

Return ONLY one of:

CHAT
COMPANY:<company_name>
MULTI_COMPANY:<company1>,<company2>,...
CLARIFY

Rules:
- CHAT → greetings, casual talk
- COMPANY → single company analysis
- MULTI_COMPANY → comparison between multiple companies
- CLARIFY → unclear company reference

User input:
\"\"\"{user_input}\"\"\"
"""
    return query_gemini(prompt).strip()


# =================================================
# Request / Response Models
# =================================================
class ChatRequest(BaseModel):
    user_input: str


class ChatResponse(BaseModel):
    intent: str
    answer: str


# =================================================
# SINGLE CHAT ENDPOINT
# =================================================
@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):

    plan = plan_user_intent(req.user_input)

    # -------- CHAT --------
    if plan == "CHAT":
        reply = query_gemini(f"Reply politely to: {req.user_input}")
        return {"intent": "CHAT", "answer": reply}

    # -------- CLARIFY --------
    if plan == "CLARIFY":
        return {
            "intent": "CLARIFY",
            "answer": "Which company would you like me to research?"
        }

    # -------- MULTI COMPANY --------
    if plan.startswith("MULTI_COMPANY:"):
        companies = [
            c.strip().lower()
            for c in plan.split("MULTI_COMPANY:", 1)[1].split(",")
        ]

        for company in companies:
            cached = load_company_state(company)
            if not cached or is_stale(cached["metadata"]["last_updated"]):
                run_full_research(company)

        answer = run_multi_company_query_pipeline(
            company_names=companies,
            user_query=req.user_input,
        )

        return {
            "intent": "MULTI_COMPANY",
            "answer": answer
        }

    # -------- SINGLE COMPANY --------
    if plan.startswith("COMPANY:"):
        company = plan.split("COMPANY:", 1)[1].strip().lower()

        cached = load_company_state(company)
        if not cached or is_stale(cached["metadata"]["last_updated"]):
            run_full_research(company)

        answer = run_query_pipeline(company, req.user_input)

        return {
            "intent": "COMPANY",
            "answer": answer
        }

    raise HTTPException(
        status_code=400,
        detail="Unable to classify user intent"
    )

@app.get("/companies")
def list_companies():
    companies = [
        p.stem for p in BASE_PATH.glob("*.json")
    ]
    return {
        "count": len(companies),
        "companies": sorted(companies)
    }

@app.get("/company/{company}")
def get_company_data(company: str):
    state = load_company_state(company.lower())

    if not state:
        raise HTTPException(
            status_code=404,
            detail="Company data not found"
        )

    return state

@app.post("/company/{company}/report")
def generate_company_report(company: str):
    state = load_company_state(company.lower())

    if not state:
        raise HTTPException(
            status_code=404,
            detail="Company data not found"
        )

    prompt = f"""
You are an investment banking analyst.

Using ONLY the structured company data below, generate
a concise professional company report covering:

1. Company overview
2. Business segments
3. Financial performance summary
4. Market position & risk
5. Recent news themes
6. High-level outlook (neutral, factual)

Do NOT invent data.
Do NOT use outside knowledge.

Company data:
{state}
"""

    report = query_gemini(prompt)

    return {
        "company": company,
        "report_generated_at": datetime.utcnow().isoformat(),
        "report": report
    }

