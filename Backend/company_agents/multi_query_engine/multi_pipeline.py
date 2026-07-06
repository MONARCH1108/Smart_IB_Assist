# multi_query_engine/multi_pipeline.py

from typing import List, Dict, Any

from company_agents.multi_query_engine.loader import load_company_json
from company_agents.multi_query_engine.retriever import retrieve_relevant_sections
from company_agents.multi_query_engine.multi_answer_engine import answer_multi_company_query


# -------------------------------------------------
# CONFIG (SINGLE SOURCE OF TRUTH)
# -------------------------------------------------
COMPANIES_STORAGE_PATH = (
    r"C:\Users\abhay\OneDrive\Desktop\Smart-IB-Assist\Smart_IB_Assist\Backend\company_agents\memory\storage\companies"
)


# -------------------------------------------------
# Multi-company Query Pipeline
# -------------------------------------------------
def run_multi_company_query_pipeline(
    company_names: List[str],
    user_query: str,
) -> str:
    """
    Deterministic multi-company comparison pipeline.

    Steps:
    1. Load JSON for each company
    2. Retrieve relevant sections per company
    3. Send combined context to LLM for comparison

    This function does NOT:
    - Fetch new data
    - Refresh memory
    - Decide staleness
    - Perform agent logic
    """

    multi_company_context: Dict[str, Dict[str, Any]] = {}

    # 1️⃣ Load + retrieve per company
    for company in company_names:
        company = company.lower()

        company_data = load_company_json(
            COMPANIES_STORAGE_PATH,
            company,
        )

        if not company_data:
            multi_company_context[company] = {
                "error": "No stored data found"
            }
            continue

        retrieved = retrieve_relevant_sections(
            company_data=company_data,
            user_query=user_query,
        )

        multi_company_context[company] = retrieved

    # 2️⃣ Comparative answer
    answer = answer_multi_company_query(
        user_query=user_query,
        multi_company_context=multi_company_context,
    )

    return answer


# -------------------------------------------------
# Manual Test
# -------------------------------------------------
if __name__ == "__main__":
    companies = ["google", "amazon"]
    query = "Compare investment strategy based on market analysis and recent news"

    result = run_multi_company_query_pipeline(
        company_names=companies,
        user_query=query,
    )

    print("\nComparative Answer:\n")
    print(result)
