from langgraph.graph import StateGraph, START, END
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.tools import tool

from utils.llm import Get_Gemini_LLM

@tool
def greet_tool()->str:
    """
    Greets the user and asks for the analysis requirements.
    
    :return: Description
    :rtype: str
    """
    return (
        "Hello!!!\n"
        "What kind of analysis would you like to perform?\n"
        "Please provide the company name(s) and your objective."
    )

@tool
def classify_intent_tool(user_input: str) -> str:
    """
    Uses LLM to classify the user's intent into one of:
    - single_company
    - multi_company
    - general_analysis
    """

    llm = Get_Gemini_LLM(
        model_name="gemini-2.5-flash",
        temperature=0
    )

    prompt = f"""
        You are an intent classification assistant.

        User query:
        "{user_input}"

        Classify the intent into exactly ONE of the following labels:
        - single_company
        - multi_company
        - general_analysis

        Rules:
        - If the query focuses on ONE company → single_company
        - If it compares or mentions MULTIPLE companies → multi_company
        - If it is broad, exploratory, or market-level → general_analysis

        Return output in this format:
        label: <one_of_the_labels>
        reason: <short explanation>
        """
    response = llm.invoke([HumanMessage(content=prompt)])
    return response.content.strip().lower()


# -------- Orchestrator LLM Factory --------
def Agent():
    """
    Smart-IB-Assist imperative runtime.

    This function defines WHAT happens.
    LangGraph will later define HOW it flows.
    """

    # 1️⃣ Greet user
    greeting = greet_tool.run({})
    print("AI:", greeting)

    # 2️⃣ Collect user input
    user_input = input("User: ").strip()

    # 3️⃣ Classify intent using LLM tool
    intent = classify_intent_tool.run({
        "user_input": user_input
    })
    print("AI (suggested agent):", intent)

    # 4️⃣ Route to appropriate agent (NEXT STEP)
    # TODO:
    # if intent == "single_company":
    #     result = single_company_agent(...)
    # elif intent == "multi_company":
    #     result = multi_company_agent(...)
    # else:
    #     result = general_analysis_agent(...)

    return {
        "greeting": greeting,
        "user_input": user_input,
        "intent": intent,
        # "result": result
    }


if __name__ == "__main__":
    Agent()