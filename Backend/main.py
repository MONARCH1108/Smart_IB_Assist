from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from datetime import datetime, timedelta
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.units import inch
from io import BytesIO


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
    BASE_PATH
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


# =================================================
# App Init
# =================================================
app = FastAPI(
    title="Smart-IB-Assist API",
    version="1.0.0",
    description="Entity-safe Smart-IB-Assist API"
)

# =================================================
# CORS CONFIGURATION (FRONTEND ENABLED)
# =================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",   # React (CRA)
        "http://localhost:5173",   # Vite
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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
    Runs ONLY on validated company names.
    """
    state = create_company_state(company_name)

    update_identity(state, get_company_profile_from_wikipedia(company_name))
    update_financials(state, get_normalized_financials(company_name))
    update_market_data(state, collect_market_data(company_name))
    update_news(state, collect_news_sentiment(company_name))

    save_company_state(state)
    return state


# =================================================
# LLM: Intent Planner
# =================================================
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
# LLM: Company Name Resolver (CRITICAL FIX)
# =================================================
def resolve_company_name(raw_name: str) -> str | None:
    """
    Resolve, normalize and validate a company name.
    Returns canonical company name or None if unclear.
    """

    prompt = f"""
You are a company name resolver.

Rules:
- Correct spelling mistakes
- Normalize to official company name
- Return ONLY the company name
- If the company is unclear, ambiguous, or not a real company → return NONE

Examples:
Input: Microsfot
Output: Microsoft

Input: Googlle
Output: Google

Input: ABC
Output: NONE

Input:
{raw_name}
"""

    result = query_gemini(prompt).strip()

    if result.upper() == "NONE":
        return None

    return result.lower()


# =================================================
# Request / Response Models
# =================================================
class ChatRequest(BaseModel):
    user_input: str


class ChatResponse(BaseModel):
    intent: str
    answer: str


# =================================================
# CHAT ENDPOINT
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
        raw_companies = [
            c.strip()
            for c in plan.split("MULTI_COMPANY:", 1)[1].split(",")
        ]

        companies: List[str] = []

        for raw in raw_companies:
            resolved = resolve_company_name(raw)
            if not resolved:
                return {
                    "intent": "CLARIFY",
                    "answer": f"I couldn’t identify the company '{raw}'. Please clarify."
                }
            companies.append(resolved)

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
        raw_company = plan.split("COMPANY:", 1)[1].strip()
        company = resolve_company_name(raw_company)

        if not company:
            return {
                "intent": "CLARIFY",
                "answer": "I couldn’t confidently identify the company. Could you clarify the company name?"
            }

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


# =================================================
# LIST ALL CACHED COMPANIES
# =================================================
@app.get("/companies")
def list_companies():
    companies = [p.stem for p in BASE_PATH.glob("*.json")]
    return {
        "count": len(companies),
        "companies": sorted(companies)
    }


# =================================================
# FETCH COMPANY DATA
# =================================================
@app.get("/company/{company}")
def get_company_data(company: str):
    state = load_company_state(company.lower())

    if not state:
        raise HTTPException(
            status_code=404,
            detail="Company data not found"
        )

    return state


# =================================================
# GENERATE COMPANY REPORT (LLM)
# =================================================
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

    # Create PDF
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        alignment=1  # Center alignment
    )

    company_style = ParagraphStyle(
        'CompanyHeader',
        parent=styles['Heading2'],
        fontSize=18,
        spaceAfter=20,
        textColor='#2E86AB'
    )

    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=12,
        spaceAfter=12,
        leading=16
    )

    # Build PDF content
    story = []

    # Title
    story.append(Paragraph("Investment Banking Analysis Report", title_style))
    story.append(Spacer(1, 12))

    # Company name
    story.append(Paragraph(f"Company: {company.upper()}", company_style))
    story.append(Spacer(1, 12))

    # Generation date
    story.append(Paragraph(f"Report Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}", normal_style))
    story.append(Spacer(1, 24))

    # Report content
    # Split report into paragraphs and add them
    paragraphs = report.split('\n\n')
    for para in paragraphs:
        if para.strip():
            story.append(Paragraph(para.strip(), normal_style))
            story.append(Spacer(1, 12))

    # Footer
    story.append(Spacer(1, 24))
    story.append(Paragraph("Generated by Smart IB Assist", ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=10,
        textColor='#666666',
        alignment=1
    )))

    doc.build(story)
    buffer.seek(0)

    return Response(
        content=buffer.getvalue(),
        media_type='application/pdf',
        headers={"Content-Disposition": f"attachment; filename={company}_analysis_report.pdf"}
    )
