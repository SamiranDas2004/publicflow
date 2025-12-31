from fastapi import APIRouter, HTTPException
from app.models.schedule import (
    GenerateBulkPostsRequest, 
    SchedulePostRequest, 
    ScheduledPostResponse, 
    CancelScheduleRequest,
    UpdatePostContentRequest
)
from app.agents.content import generate_content
from app.services.post_scheduler import schedule_multiple_posts, cancel_scheduled_post, get_scheduled_posts, update_post_content
import uuid

router = APIRouter()


@router.post("/generate-bulk")
def generate_bulk_posts(request: GenerateBulkPostsRequest):
    """Generate multiple unique posts for review (not scheduled yet)"""
    try:
        generated_posts = []
        
        for i in range(request.post_count):
            variation_prompts = [
                f"Create a professional LinkedIn post about: {request.topic}",
                f"Write an engaging LinkedIn post discussing: {request.topic}",
                f"Generate a thought-provoking LinkedIn post on: {request.topic}",
                f"Craft an informative LinkedIn post about: {request.topic}",
                f"Compose an insightful LinkedIn post regarding: {request.topic}",
            ]
            
            prompt = f"""
            {variation_prompts[i % len(variation_prompts)]}
            
            Requirements:
            - Make it unique and different from other posts
            - Keep it engaging and professional
            - Maximum 3000 characters for LinkedIn
            - Include relevant hashtags
            - Variation {i+1} of {request.post_count}
            """
            
            content = generate_content(prompt)
            generated_posts.append({
                "id": str(uuid.uuid4()),
                "content": content,
                "order": i + 1
            })
        
        return {
            "posts": generated_posts,
            "message": f"Generated {len(generated_posts)} posts for review"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/schedule", response_model=ScheduledPostResponse)
def schedule_posts(request: SchedulePostRequest):
    """Schedule reviewed posts"""
    try:
        schedule_id = str(uuid.uuid4())
        
        # Extract content and times from posts
        posts_data = [(p["content"], p["scheduled_time"]) for p in request.posts]
        
        result = schedule_multiple_posts(
            posts_data=posts_data,
            user_id=request.user_id
        )
        
        if not result["success"]:
            raise HTTPException(status_code=500, detail=result["error"])
        
        return ScheduledPostResponse(
            schedule_id=schedule_id,
            scheduled_posts=result["scheduled_posts"],
            message=result["message"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/update-content")
def update_content(request: UpdatePostContentRequest):
    """Update content of a scheduled post"""
    result = update_post_content(request.post_id, request.new_content)
    
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result["error"])
    
    return result


@router.post("/cancel")
def cancel_schedule(request: CancelScheduleRequest):
    """Cancel a scheduled post"""
    result = cancel_scheduled_post(request.post_id)
    
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result["error"])
    
    return result


@router.get("/list/{user_id}")
def list_scheduled_posts(user_id: str):
    """Get all scheduled posts for a user"""
    try:
        posts = get_scheduled_posts(user_id)
        return {"scheduled_posts": posts}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
