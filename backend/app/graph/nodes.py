from app.agents.content import generate_content
from app.agents.formatter import format_for_platform
from app.graph.state import AgentState, PostContent
from app.memory.vector_store import get_vector_store
from app.core.llm import get_llm
import re


def analyze_content_node(state: AgentState) -> AgentState:
    """Analyze if user content needs personal data from vector DB"""
    llm = get_llm()
    
    prompt = f"""
    Analyze this user request: "{state['user_content']}"
    
    Does this request need personal user data (skills, experience, preferences) to create the post?
    
    Examples that NEED user data:
    - "make a tweet about my skills"
    - "post about my job experience"
    - "create content based on my interests"
    - "job openings according to my skills"
    
    Examples that DON'T need user data:
    - "nasa"
    - "AI trends 2024"
    - "climate change"
    - "tech news"
    
    Answer only: YES or NO
    """
    
    response = llm.invoke(prompt)
    needs_data = "yes" in response.content.lower()
    state["needs_user_data"] = needs_data
    
    return state


def fetch_user_context_node(state: AgentState) -> AgentState:
    """Fetch user context from vector database if needed"""
    if not state["needs_user_data"]:
        state["user_context"] = None
        return state
    
    vector_store = get_vector_store()
    # Search for user's personal data and previous posts
    docs = vector_store.similarity_search(state["user_content"], k=5)
    
    if docs:
        context = "\n".join([doc.page_content for doc in docs])
        state["user_context"] = context
    else:
        state["user_context"] = "No relevant user data found"
    
    return state



def clean_post_formatting(content: str) -> str:
    """
    Enforce LinkedIn post rules:
    - No asterisks (*) anywhere
    - Hashtags (#) allowed ONLY in final hashtag section
    - No markdown formatting
    """

    # Normalize line endings
    content = content.replace('\r\n', '\n').strip()

    lines = content.split('\n')

    body_lines = []
    hashtag_lines = []

    for line in lines:
        stripped = line.strip()

        # Line is a hashtag line ONLY if it starts with #
        if stripped.startswith('#'):
            hashtag_lines.append(stripped)
        else:
            body_lines.append(line)

    # Join body and clean forbidden characters
    body = '\n'.join(body_lines)

    # Remove ALL asterisks
    body = body.replace('*', '')

    # Remove ANY hashtags accidentally in body text
    body = re.sub(r'#\w+', '', body)

    # Clean markdown remnants
    body = re.sub(r'_{1,3}', '', body)
    body = re.sub(r'`+', '', body)

    # Remove numbered lists (1. 2. etc.)
    body = re.sub(r'^\s*\d+\.\s+', '', body, flags=re.MULTILINE)

    # Remove bullet points (-, •)
    body = re.sub(r'^\s*[-•]\s+', '', body, flags=re.MULTILINE)

    # Collapse extra newlines
    body = re.sub(r'\n{3,}', '\n\n', body).strip()

    # Clean hashtags section (NO asterisks allowed here either)
    hashtags = '\n'.join(hashtag_lines)
    hashtags = hashtags.replace('*', '')

    # Final output
    if hashtags:
        return f"{body}\n\n{hashtags}".strip()

    return body





def content_generation_node(state: AgentState) -> AgentState:
    """Generate content based on user request and context"""
    base_prompt = f"""
You are writing a LinkedIn post. Topic: {state['user_content']}

FORMATTING RULES (MANDATORY - DO NOT BREAK THESE):
1. NO asterisks (**) anywhere in the post
2. NO hashtags (##) for headers
3. NO numbered lists like "1." or "2."
4. NO bullet points (•, -, *)
5. Use ONLY 1-2 emojis total in the entire post
6. Write in flowing paragraphs only
7. Maximum 2500 characters
8. End with 3-5 hashtags on a new line

STYLE:
- Write like a human sharing a personal thought or experience
- Be conversational and authentic, not corporate or formal
- Use short paragraphs for readability
"""
    
    if state["needs_user_data"] and state["user_context"]:
        prompt = f"""
        {base_prompt}
        
        Use this user context to personalize the content:
        {state['user_context']}
        
        Make it personal and relevant to the user.
        """
    else:
        prompt = base_prompt
    
    # Handle regeneration with feedback
    if state.get("regeneration_count", 0) > 0:
        if state.get("feedback"):
            prompt += f"\n\nUser feedback on previous version: {state['feedback']}\nImprove based on this feedback."
        else:
            prompt += "\n\nPrevious version was rejected. Try a completely different approach and tone."
    
    content_text = generate_content(prompt)
    cleaned_content = clean_post_formatting(content_text)
    formatted_content = format_for_platform(cleaned_content, state["platform"])
    
    state["generated_content"] = PostContent(
        text=formatted_content["text"],
        platform=state["platform"],
        hashtags=formatted_content["hashtags"],
        mentions=formatted_content["mentions"]
    )
    return state


def human_approval_node(state: AgentState) -> AgentState:
    """Human-in-the-loop approval step"""
    # This will be handled by the API endpoint
    # Reset approval status for new content
    state["approved"] = None
    return state


def regeneration_node(state: AgentState) -> AgentState:
    """Handle post regeneration after rejection"""
    state["regeneration_count"] += 1
    # Clear previous content to force regeneration
    state["generated_content"] = None
    return state


def posting_node(state: AgentState) -> AgentState:
    """Post content to LinkedIn"""
    from app.services.linkedin import post_to_linkedin
    
    user_id = state.get("user_id", "default_user")
    result = post_to_linkedin(state["generated_content"].text, user_id)
    state["posted"] = result["success"]
    return state