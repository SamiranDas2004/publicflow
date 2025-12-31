from app.graph.batch_state import BatchPostState, QueuedPost
from app.agents.content import generate_content
import uuid
import re


import re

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



def generate_post_node(state: BatchPostState) -> BatchPostState:
    """Generate a single post in the batch"""
    try:
        prompt = f"""
You are writing a LinkedIn post. Topic: {state['topic']}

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
- This is post {state['current_post_number']} of {state['total_posts']}
"""

        # Include previous approved posts so LLM can avoid repetition
        if state['approved_queue']:
            prompt += "\n\nPREVIOUS POSTS (avoid repeating these angles):\n"
            for i, queued_post in enumerate(state['approved_queue'], 1):
                lines = queued_post.content.split('\n')
                first_para = lines[0] if lines else queued_post.content
                theme = first_para[:300].strip()
                prompt += f"- Post {i}: {theme}\n"
            prompt += "\nMake this post unique with a different angle or perspective.\n"
        
        if state['regeneration_count'] > 0 and state['feedback']:
            prompt += f"\n\nUSER FEEDBACK (address this):\n{state['feedback']}\n"
        
        content = generate_content(prompt)
        
        # Clean up any markdown formatting that slipped through
        content = clean_post_formatting(content)
        
        post_id = str(uuid.uuid4())
        
        state['current_content'] = content
        state['current_post_id'] = post_id
        state['approved'] = None  # Reset approval status
        
        return state
        
    except Exception as e:
        state['error'] = str(e)
        return state


def human_approval_node(state: BatchPostState) -> BatchPostState:
    """Wait for human approval - handled by API endpoint"""
    # This node just marks that we're waiting for approval
    # Actual approval happens via API call
    return state


def handle_approval_node(state: BatchPostState) -> BatchPostState:
    """Handle approved post - add to queue"""
    if state['approved'] and state['current_content'] and state['current_post_id']:
        # Check if this post is already in the queue (prevent duplicates)
        already_queued = any(p.post_id == state['current_post_id'] for p in state['approved_queue'])
        
        if not already_queued:
            # Add to approved queue
            queued_post = QueuedPost(
                content=state['current_content'],
                order=state['current_post_number'],
                post_id=state['current_post_id']
            )
            state['approved_queue'].append(queued_post)
            
            # Move to next post
            state['current_post_number'] += 1
            state['regeneration_count'] = 0
            state['feedback'] = None
            
            # Clear current post data to prevent re-approval
            state['current_content'] = None
            state['current_post_id'] = None
            
            # Check if batch is complete
            if state['current_post_number'] > state['total_posts']:
                state['batch_complete'] = True
    
    return state


def handle_rejection_node(state: BatchPostState) -> BatchPostState:
    """Handle rejected post - prepare for regeneration"""
    state['regeneration_count'] += 1
    state['approved'] = None
    # Keep same post number to regenerate
    return state


def schedule_queue_node(state: BatchPostState) -> BatchPostState:
    """Schedule all posts in the queue"""
    from datetime import datetime, timedelta
    from app.services.post_scheduler import schedule_multiple_posts
    from dateutil import parser
    
    if not state['batch_complete'] or not state['approved_queue']:
        return state
    
    try:
        # Parse start time
        start_time = parser.parse(state['start_time'])
        interval = state['interval_hours']
        
        # Prepare posts with scheduled times
        posts_data = []
        for i, queued_post in enumerate(state['approved_queue']):
            post_time = start_time + timedelta(hours=i * interval)
            posts_data.append((queued_post.content, post_time.isoformat()))
        
        # Schedule all posts
        result = schedule_multiple_posts(
            posts_data=posts_data,
            user_id=state['user_id']
        )
        
        if not result['success']:
            state['error'] = result['error']
        
    except Exception as e:
        state['error'] = str(e)
    
    return state
