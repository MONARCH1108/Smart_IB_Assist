from typing import Dict, Any
import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()


# -------------------------------------------------
# Gemini LLM (local, self-contained)
# -------------------------------------------------
def query_gemini(prompt: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise EnvironmentError("GEMINI_API_KEY not set in environment")

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.5-flash")

    response = model.generate_content(prompt)
    return response.text.strip()


# -------------------------------------------------
# Multi-company Answer Engine
# -------------------------------------------------
def answer_multi_company_query(
    user_query: str,
    multi_company_context: Dict[str, Dict[str, Any]],
) -> str:
    prompt = f"""
You are Smart-IB-Assist, a senior investment banking analyst.

You are performing a MULTI-COMPANY COMPARATIVE ANALYSIS.

STRICT RULES (MANDATORY):
- Use ONLY the provided data context
- DO NOT use outside knowledge
- DO NOT assume missing values
- DO NOT infer trends not explicitly present
- If a company lacks a metric, clearly state it
- Numbers must match the data EXACTLY
- Be factual, analytical, and neutral in tone

ANALYSIS STYLE:
- Side-by-side comparison
- Bullet points or structured sections
- Highlight differences and similarities
- No storytelling, no hype, no speculation

USER QUESTION:
\"\"\"{user_query}\"\"\"

DATA CONTEXT (JSON):
{multi_company_context}

EXPECTED OUTPUT FORMAT:
- Metric-wise sections (if applicable)
- Company-wise comparison under each metric
- Explicit notes on missing data
- Short concluding insight (1–2 lines max)

FINAL ANSWER:
"""

    return query_gemini(prompt)


# -------------------------------------------------
# Manual Test
# -------------------------------------------------
if __name__ == "__main__":
    example_context = {
        "apple": {
            "financials": {
                "revenue": "391B USD",
                "net_income": "97B USD"
            }
        },
        "microsoft": {
            "financials": {
                "revenue": "212B USD",
                "net_income": "73B USD"
            }
        }
    }

    query = "Compare revenue and profitability between Apple and Microsoft"

    answer = answer_multi_company_query(query, example_context)
    print("\nComparative Answer:\n")
    print(answer)
