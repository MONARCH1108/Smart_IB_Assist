# multi_query_engine/multi_pipeline.py

from typing import List, Dict, Any

from loader import load_company_json
from retriever import retrieve_relevant_sections
from multi_answer_engine import answer_multi_company_query


# -------------------------------------------------
# Multi-company Query Pipeline
# -------------------------------------------------
def run_multi_company_query_pipeline(
    company_names: List[str],
    user_query: str,
) -> str:
    """
    Deterministic multi-company query pipeline.

    Steps:
    1. Load JSON for each company from storage
    2. Retrieve relevant sections per company
    3. Answer comparatively using LLM

    This function does NOT:
    - Fetch new data
    - Refresh memory
    - Decide staleness
    - Perform agent logic
    """

    # 🔒 Fixed storage path (same pattern as single-company pipeline)
    COMPANIES_PATH = (
        r"C:\Users\abhay\OneDrive\Desktop\Smart-IB-Assist\Smart_IB_Assist\company_agents\memory\storage\companies"
    )

    multi_company_context: Dict[str, Dict[str, Any]] = {}

    # 1️⃣ Load + retrieve per company
    for company in company_names:
        company = company.lower()

        company_data = load_company_json(
            COMPANIES_PATH,
            company
        )

        if not company_data:
            multi_company_context[company] = {
                "error": "No stored data found. Run research first."
            }
            continue

        retrieved_context = retrieve_relevant_sections(
            company_data=company_data,
            user_query=user_query,
        )

        multi_company_context[company] = retrieved_context

    # 2️⃣ Generate comparative answer
    answer = answer_multi_company_query(
        user_query=user_query,
        multi_company_context=multi_company_context,
    )

    return answer


# -------------------------------------------------
# Manual Test
# -------------------------------------------------
if __name__ == "__main__":
    companies = ["apple", "microsoft"]
    query = "Compare revenue, profitability, and market performance"

    result = run_multi_company_query_pipeline(
        company_names=companies,
        user_query=query,
    )

    print("\nComparative Answer:\n")
    print(result)
