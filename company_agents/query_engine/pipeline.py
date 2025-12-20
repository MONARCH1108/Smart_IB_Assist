from typing import Optional


from query_engine.loader import load_company_json
from query_engine.retriever import retrieve_relevant_sections
from query_engine.answer_engine import answer_query

"""
from loader import load_company_json
from retriever import retrieve_relevant_sections
from answer_engine import answer_query
"""


def run_query_pipeline(
    company_name: str,
    user_query: str,
) -> str:
    """
    Deterministic query pipeline.

    Steps:
    1. Load company JSON from storage
    2. Retrieve relevant sections based on query
    3. Answer using LLM strictly from retrieved context

    This function does NOT:
    - Fetch data
    - Refresh memory
    - Decide staleness
    - Perform agent logic
    """

    # 1️⃣ Load company data
    company_data = load_company_json(
        r"C:\Users\abhay\OneDrive\Desktop\Smart-IB-Assist\Smart_IB_Assist\single_company_agent\memory\storage\companies",
        company_name
    )

    if not company_data:
        return (
            f"No stored data found for '{company_name}'. "
            f"Please run company research first."
        )

    # 2️⃣ Retrieve relevant context
    retrieved_context = retrieve_relevant_sections(
        company_data=company_data,
        user_query=user_query,
    )

    if not retrieved_context:
        return "No relevant information found in stored data."

    # 3️⃣ Generate answer
    answer = answer_query(
        user_query=user_query,
        retrieved_context=retrieved_context,
    )

    return answer


# -------------------------------------------------
# Manual Test
# -------------------------------------------------
if __name__ == "__main__":
    company = "apple"
    query = "What is the revenue growth and recent performance?"

    result = run_query_pipeline(company, query)
    print("\nAnswer:\n")
    print(result)
