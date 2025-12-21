from typing import Dict, Any

def retrieve_multi_company_sections(
    companies_data: Dict[str, Dict[str, Any]],
    user_query: str,
) -> Dict[str, Dict[str, Any]]:
    
    query=user_query.lower()
    result:Dict[str, Dict[str, Any]] = {}

     # ------------------ signal detection ------------------
    want_financials = any(k in query for k in [
        "revenue", "profit", "income", "financial",
        "growth", "margin", "cash", "balance"
    ])

    want_market = any(k in query for k in [
        "stock", "price", "returns",
        "volatility", "drawdown", "market"
    ])

    want_news = any(k in query for k in [
        "news", "sentiment", "recent",
        "controversy", "headline"
    ])

    want_profile = any(k in query for k in [
        "company", "business", "ceo",
        "founded", "overview", "who"
    ])

      # ------------------ per-company extraction ------------------
    for company, data in companies_data.items():
        context: Dict[str, Any] = {}

        if want_profile:
            context["identity"] = data.get("identity")

        if want_financials:
            context["financials"] = data.get("financials")

        if want_market:
            context["market_data"] = data.get("market_data")

        if want_news:
            context["news"] = data.get("news")

        # Fallback if nothing matched
        if not context:
            context = {
                "identity": data.get("identity"),
                "financials": data.get("financials"),
            }

        result[company] = context

    return result