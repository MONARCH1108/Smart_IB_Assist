from llm.llm import query_gemini
from datetime import datetime, timedelta

from memory.company_state import (
    create_company_state,
    load_company_state,
    save_company_state,
    update_identity,
    update_financials,
    update_market_data,
    update_news,
)

from research.collect_company_profile import get_company_profile_from_wikipedia
from research.normalize_financial import get_normalized_financials
from research.collect_market_data import collect_market_data
from research.collect_news_sentiment import collect_news_sentiment


# -------------------------------------------------
# Research Pipeline (SAFE + JSON-COMPATIBLE)
# -------------------------------------------------
def run_full_research(company_name: str) -> dict:
    """
    Runs full deterministic research pipeline.
    ALL state mutations go through update_* functions.
    """

    state = create_company_state(company_name)

    # ✅ SAFE updates (NO raw assignment)
    update_identity(
        state,
        get_company_profile_from_wikipedia(company_name)
    )

    update_financials(
        state,
        get_normalized_financials(company_name)
    )

    update_market_data(
        state,
        collect_market_data(company_name)
    )

    update_news(
        state,
        collect_news_sentiment(company_name)
    )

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
    Classifies user intent using Gemini.
    Output MUST be one of:
    - CHAT
    - COMPANY:<company_name>
    - CLARIFY
    """

    prompt = f"""
You are an intent classifier.

Return ONLY one of the following:

CHAT
COMPANY:<company_name>
CLARIFY

Rules:
- CHAT → greetings, casual conversation, unrelated questions
- COMPANY → clear intent to research a real company
- CLARIFY → company mentioned but name is unclear

User input:
\"\"\"{user_input}\"\"\"
"""

    return query_gemini(prompt).strip()


# -------------------------------------------------
# Chat Loop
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

        # ---------------- COMPANY ----------------
        if plan.startswith("COMPANY:"):
            company = plan.split("COMPANY:", 1)[1].strip().lower()

            cached = load_company_state(company)

            if cached:
                if not is_stale(cached["metadata"]["last_updated"]):
                    print(
                        f"\nAssistant: I already have recent data on {company}. "
                        f"What would you like to analyze?\n"
                    )
                    continue

                print(f"\nAssistant: Data for {company} is outdated. Refreshing research...\n")
            else:
                print(f"\nAssistant: Gathering full research on {company}...\n")

            run_full_research(company)

            print(
                f"Assistant: Research completed for {company}. "
                f"What would you like to analyze?\n"
            )
