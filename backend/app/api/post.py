from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.models.post import PostRequest, PostResponse, ApprovalRequest
from app.graph.graph import social_media_graph
from app.graph.state import AgentState
from app.memory.vector_store import get_vector_store
from langchain_core.documents import Document
from app.database.connection import get_db
from app.database.models import Post as DBPost, PostStatusEnum
import uuid
import json

router = APIRouter()


@router.post("/generate", response_model=PostResponse)
def generate_post(request: PostRequest, db: Session = Depends(get_db)):
    """Generate social media content using LangGraph"""
    try:
        # Initialize state
        initial_state: AgentState = {
            "user_content": request.topic,
            "platform": request.platform or "linkedin",
            "needs_user_data": False,
            "user_context": None,
            "generated_content": None,
            "approved": None,
            "feedback": None,
            "regeneration_count": 0,
            "posted": False,
            "user_id": getattr(request, 'user_id', 'default_user')
        }
        
        # Run the graph until approval step
        result = social_media_graph.invoke(initial_state)
        
        if not result["generated_content"]:
            raise HTTPException(status_code=500, detail="Failed to generate content")
        
        # Save to database
        post_id = str(uuid.uuid4())
        db_post = DBPost(
            id=post_id,
            user_id=request.user_id or 'default_user',
            user_content=request.topic,
            platform=result["platform"],
            generated_content=result["generated_content"].text,
            hashtags=result["generated_content"].hashtags,
            mentions=result["generated_content"].mentions,
            status=PostStatusEnum.pending_approval,
            needs_user_data=result["needs_user_data"],
            regeneration_count=0
        )
        db.add(db_post)
        db.commit()
        db.refresh(db_post)
        
        return PostResponse(
            post_id=post_id,
            content=result["generated_content"].text,
            platform=result["platform"],
            hashtags=result["generated_content"].hashtags,
            mentions=result["generated_content"].mentions,
            status="pending_approval"
        )
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/approve/{post_id}")
def approve_post(post_id: str, request: ApprovalRequest, db: Session = Depends(get_db)):
    """Human-in-the-loop approval for generated posts"""
    # Fetch post from database
    db_post = db.query(DBPost).filter(DBPost.id == post_id).first()
    if not db_post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    if request.approved:
        # Post to LinkedIn
        from app.services.linkedin import post_to_linkedin
        
        if db_post.platform.value == "linkedin":
            result = post_to_linkedin(db_post.generated_content, db_post.user_id)
        else:
            raise HTTPException(status_code=400, detail="Unsupported platform")
        
        # Update database
        if result["success"]:
            db_post.status = PostStatusEnum.posted
        else:
            raise HTTPException(status_code=500, detail=result.get("error", "Failed to post"))
        db.commit()
        
        # Store successful post in vector store for future context
        vector_store = get_vector_store()
        doc = Document(
            page_content=db_post.generated_content,
            metadata={
                "user_content": db_post.user_content,
                "platform": db_post.platform.value,
                "posted": True,
                "type": "successful_post",
                "user_id": db_post.user_id
            }
        )
        vector_store.add_documents([doc])
        
        return {
            "message": "Post approved and published",
            "posted": result["success"],
            "tweet_id": result.get("tweet_id")
        }
    else:
        # Reconstruct state for regeneration
        post_state: AgentState = {
            "user_content": db_post.user_content,
            "platform": db_post.platform.value,
            "needs_user_data": db_post.needs_user_data,
            "user_context": None,
            "generated_content": None,
            "approved": False,
            "feedback": request.feedback,
            "regeneration_count": db_post.regeneration_count,
            "posted": False,
            "user_id": db_post.user_id
        }
        
        # Regenerate content
        regenerated_result = social_media_graph.invoke(post_state)
        
        # Update database with new content
        db_post.generated_content = regenerated_result["generated_content"].text
        db_post.hashtags = regenerated_result["generated_content"].hashtags
        db_post.mentions = regenerated_result["generated_content"].mentions
        db_post.regeneration_count += 1
        db_post.feedback = request.feedback
        db_post.status = PostStatusEnum.rejected
        db.commit()
        
        return {
            "message": "Post rejected and regenerated",
            "new_content": regenerated_result["generated_content"].text,
            "regeneration_count": db_post.regeneration_count
        }


@router.get("/pending")
def get_pending_posts(db: Session = Depends(get_db)):
    """Get all pending posts for approval"""
    pending = db.query(DBPost).filter(DBPost.status == PostStatusEnum.pending_approval).all()
    return {
        "pending_posts": [
            {
                "post_id": post.id,
                "user_content": post.user_content,
                "platform": post.platform.value,
                "content": post.generated_content,
                "needs_user_data": post.needs_user_data,
                "regeneration_count": post.regeneration_count,
                "created_at": post.created_at.isoformat()
            }
            for post in pending
        ]
    }
