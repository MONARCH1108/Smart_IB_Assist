import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

def query_gemini(prompt: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise EnvironmentError("GEMINI_API_KEY not set")

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.5-pro")

    response = model.generate_content(prompt)
    return response.text.strip()
