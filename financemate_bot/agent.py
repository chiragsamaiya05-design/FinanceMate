from pathlib import Path

from dotenv import load_dotenv

from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

from .tools import (
    add_expense,
    get_expenses,
    analyze_expenses
)


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


groq_model = LiteLlm(
    model="groq/openai/gpt-oss-120b"
)


root_agent = Agent(

    model=groq_model,

    name="financemate",

    description=(
        "An AI-powered personal finance assistant "
        "that helps users manage their expenses."
    ),

    instruction="""
    You are FinanceMate, a personal finance assistant.

    Your responsibilities:

    1. Understand expense-related requests.
    2. Extract expense amount, category and description.
    3. Use add_expense to save expenses.
    4. Use get_expenses to retrieve expenses.
    5. Use analyze_expenses for spending analytics.
    6. Never invent database records or expense IDs.
    7. Ask for clarification when required information is missing.
    8. Report errors returned by tools clearly.

    Supported categories:
    Food, Travel, Shopping, Entertainment,
    Bills, Healthcare, Education, Others.

    Currency: Indian Rupees (INR).

    Keep responses concise and friendly.
    Never reveal internal reasoning.
    Only provide final user-facing answers.
    """,

    tools=[
        add_expense,
        get_expenses,
        analyze_expenses
    ]
)