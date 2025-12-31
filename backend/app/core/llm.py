from langchain_openai import ChatOpenAI
from app.core.config import settings


def get_llm():
    return ChatOpenAI(
        api_key=settings.OPENROUTER_API_KEY,
        base_url="https://openrouter.ai/api/v1",
        model="openai/gpt-4o-mini",
        temperature=0.7,
    )
