from app.core.llm import get_llm


def detect_intent(query: str) -> str:
    """Detect user intent using LLM"""
    llm = get_llm()
    
    prompt = f"""
    Analyze the following query and determine the intent:
    Query: {query}
    
    Possible intents:
    - content_creation: User wants to create social media content
    - scheduling: User wants to schedule a post
    - analytics: User wants to see post performance
    - general: General inquiry
    
    Return only the intent name.
    """
    
    response = llm.invoke(prompt)
    intent = response.content.strip().lower()
    
    # Fallback to simple keyword matching
    if intent not in ["content_creation", "scheduling", "analytics", "general"]:
        if any(word in query.lower() for word in ["create", "post", "write", "generate"]):
            return "content_creation"
        elif any(word in query.lower() for word in ["schedule", "later", "time"]):
            return "scheduling"
        elif any(word in query.lower() for word in ["analytics", "performance", "stats"]):
            return "analytics"
        else:
            return "general"
    
    return intent
