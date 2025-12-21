# single_company_agent/query_engine/answer_engine.py

from typing import Dict, Any
import os
import google.generativeai as genai
from dotenv import load_dotenv

# -------------------------------------------------
# Gemini LLM (local, stable)
# -------------------------------------------------
load_dotenv()

def query_gemini(prompt: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise EnvironmentError("GEMINI_API_KEY not set")

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.5-flash")

    response = model.generate_content(prompt)
    return response.text.strip()


# -------------------------------------------------
# Answer Engine
# -------------------------------------------------
def answer_query(
    user_query: str,
    retrieved_context: Dict[str, Any],
) -> str:
    """
    Answer user query strictly using retrieved company JSON.
    """

    prompt = f"""
You are Smart-IB-Assist, a professional investment research assistant.

You are given:
1. A USER QUESTION
2. A DATA CONTEXT extracted from company research (JSON)

STRICT RULES (VERY IMPORTANT):
- Use ONLY the provided data context
- DO NOT use outside knowledge
- DO NOT guess or infer missing facts
- DO NOT fabricate numbers or trends
- If the answer is not present in the data, say:
  "The available data does not contain this information."

Your task:
- Answer the user's question clearly and concisely
- Use bullet points or short paragraphs if helpful
- Stay analytical and factual (investment-banking style)

USER QUESTION:
\"\"\"{user_query}\"\"\"

DATA CONTEXT (JSON):
{retrieved_context}

FINAL ANSWER:
"""

    return query_gemini(prompt)


# -------------------------------------------------
# Manual Test
# -------------------------------------------------
if __name__ == "__main__":
    example_context = {
        "financials": {
            "revenue": "391B USD",
            "net_income": "97B USD"
        }
    }

    q = "What is the revenue and profitability of the company?"

    ans = answer_query(q, example_context)
    print("\nAnswer:\n", ans)
