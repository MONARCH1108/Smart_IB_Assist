from typing import Dict, Any, List


def retrieve_relevant_sections(
    company_data: Dict[str, Any],
    user_query: str,
) -> Dict[str, Any]:
    """
    Select relevant parts of company JSON based on user query.
    Rule-based retrieval (fast, deterministic).
    """

    query = user_query.lower()
    context: Dict[str, Any] = {}

    # --- Financial signals ---
    if any(k in query for k in [
        "revenue", "profit", "income", "financial",
        "margin", "cash", "balance", "growth"
    ]):
        context["financials"] = company_data.get("financials")

    # --- Market signals ---
    if any(k in query for k in [
        "stock", "price", "volatility", "drawdown",
        "returns", "market", "trading"
    ]):
        context["market_data"] = company_data.get("market_data")

    # --- News / sentiment ---
    if any(k in query for k in [
        "news", "sentiment", "headline",
        "recent", "controversy"
    ]):
        context["news"] = company_data.get("news")

    # --- Company profile ---
    if any(k in query for k in [
        "company", "business", "founded",
        "ceo", "what does", "who is"
    ]):
        context["identity"] = company_data.get("identity")

    # --- Fallback: if nothing matched ---
    if not context:
        context = {
            "identity": company_data.get("identity"),
            "financials": company_data.get("financials"),
            "market_data": company_data.get("market_data"),
        }

    return context

if __name__ == "__main__":
    from loader import load_company_json

    data = load_company_json(
        companies_dir=r"C:\Users\abhay\OneDrive\Desktop\Smart-IB-Assist\Smart_IB_Assist\single_company_agent\memory\storage\companies",
        company_name="apple"
    )

    query = "What is the market growth of Apple?"
    ctx = retrieve_relevant_sections(data, query)
    print("Retrieved sections:")
    print(ctx.keys())
