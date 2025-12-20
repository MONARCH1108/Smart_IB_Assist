from research.collect_company_profile import get_company_profile_from_wikipedia
from research.collect_financials import collect_financials_from_yahoo
from research.normalize_financial import get_normalized_financials
from research.collect_market_data import collect_market_data
from research.collect_news_sentiment import collect_news_sentiment

from memory.company_state import (
    create_company_state,
    update_identity,
    update_financials,
    update_market_data,
    update_news,
    save_company_state,
    load_company_state,
)

# -------------------------------------------------
# Phase 1: Run Research
# -------------------------------------------------
def run_research(company_name: str) -> dict:
    """
    Runs all research collectors once and stores results in company_state JSON.
    """

    # 1️⃣ Initialize state
    state = create_company_state(company_name)

    # 2️⃣ Company profile (Wikipedia)
    identity = get_company_profile_from_wikipedia(company_name)
    update_identity(state, identity)

    # 3️⃣ Financials (Yahoo Finance → normalized)
    financials = get_normalized_financials(company_name)
    update_financials(state, financials)

    # 4️⃣ Market data (prices, returns, risk)
    market_data = collect_market_data(company_name)
    update_market_data(state, market_data)

    # 5️⃣ News (NewsAPI + GNews)
    news = collect_news_sentiment(company_name)
    update_news(state, news)

    # 6️⃣ Persist to JSON
    save_company_state(state)

    return state

# -------------------------------------------------
# Manual Test
# -------------------------------------------------
if __name__ == "__main__":
    company = input("Enter company name: ").strip()

    print("\nRunning research...")
    state = run_research(company)

    print("\nResearch completed and stored.")
    print("Stored keys:", list(state.keys()))

    print("\nReloading from JSON to verify...")
    loaded = load_company_state(company)

    print("Reload successful:", loaded is not None)
    print("Company:", loaded["company_name"])
    print("Has financials:", loaded["financials"] is not None)
    print("Has market data:", loaded["market_data"] is not None)
    print("Has news:", loaded["news"] is not None)