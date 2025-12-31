from app.core.llm import get_llm


def generate_content(prompt: str) -> str:
    llm = get_llm()
    response = llm.invoke(prompt)
    return response.content
