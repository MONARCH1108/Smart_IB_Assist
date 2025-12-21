from datetime import datetime, timedelta
from typing import List

from company_agents.llm.llm import query_gemini

from company_agents.memory.company_state import (
    create_company_state,
    load_company_state,
    save_company_state,
    update_identity,
    update_financials,
    update_market_data,
    update_news,
)

from company_agents.research.collect_company_profile import get_company_profile_from_wikipedia
from company_agents.research.normalize_financial import get_normalized_financials
from company_agents.research.collect_market_data import collect_market_data
from company_agents.research.collect_news_sentiment import collect_news_sentiment

from company_agents.query_engine.pipeline import run_query_pipeline
from company_agents.multi_query_engine.multi_pipeline import run_multi_company_query_pipeline


# -------------------------------------------------
# Research Pipeline (SAFE + JSON-COMPATIBLE)
# -------------------------------------------------
def run_full_research(company_name: str) -> dict:
    state = create_company_state(company_name)

    update_identity(state, get_company_profile_from_wikipedia(company_name))
    update_financials(state, get_normalized_financials(company_name))
    update_market_data(state, collect_market_data(company_name))
    update_news(state, collect_news_sentiment(company_name))

    save_company_state(state)
    return state


# -------------------------------------------------
# Staleness Check
# -------------------------------------------------
def is_stale(last_updated: str, days: int = 7) -> bool:
    last = datetime.fromisoformat(last_updated)
    return datetime.utcnow() - last > timedelta(days=days)


# -------------------------------------------------
# Intent Planner (LLM)
# -------------------------------------------------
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


# -------------------------------------------------
# Chat Loop (AGENT)
# -------------------------------------------------
if __name__ == "__main__":
    print("\nSmart-IB-Assist (type 'exit' to quit)\n")

    while True:
        user_input = input("User: ").strip()
        if user_input.lower() == "exit":
            break

        plan = plan_user_intent(user_input)

        # ---------------- CHAT ----------------
        if plan == "CHAT":
            reply = query_gemini(f"Reply politely to: {user_input}")
            print(f"\nAssistant: {reply}\n")
            continue

        # ---------------- CLARIFY ----------------
        if plan == "CLARIFY":
            print("\nAssistant: Which company would you like me to research?\n")
            continue

        # ---------------- MULTI COMPANY ----------------
        if plan.startswith("MULTI_COMPANY:"):
            companies = [
                c.strip().lower()
                for c in plan.split("MULTI_COMPANY:", 1)[1].split(",")
            ]

            # Ensure data exists & is fresh
            for company in companies:
                cached = load_company_state(company)
                if not cached or is_stale(cached["metadata"]["last_updated"]):
                    print(f"\nAssistant: Gathering or refreshing data for {company}...\n")
                    run_full_research(company)

            answer = run_multi_company_query_pipeline(
                company_names=companies,
                user_query=user_input,
            )

            print(f"\nAssistant:\n{answer}\n")
            continue

        # ---------------- SINGLE COMPANY ----------------
        if plan.startswith("COMPANY:"):
            company = plan.split("COMPANY:", 1)[1].strip().lower()

            cached = load_company_state(company)

            if cached and not is_stale(cached["metadata"]["last_updated"]):
                answer = run_query_pipeline(company, user_input)
                print(f"\nAssistant:\n{answer}\n")
                continue

            print(f"\nAssistant: Gathering full research on {company}...\n")
            run_full_research(company)

            answer = run_query_pipeline(company, user_input)
            print(f"\nAssistant:\n{answer}\n")
