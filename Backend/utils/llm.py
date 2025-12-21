from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

def Get_Gemini_LLM(model_name: str, temperature: float):
    return ChatGoogleGenerativeAI(
        model = model_name,
        temperature=temperature
    )