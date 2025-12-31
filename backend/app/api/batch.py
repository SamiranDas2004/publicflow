from fastapi import APIRouter, HTTPException
from app.models.batch import StartBatchRequest, BatchApprovalRequest, BatchStatusResponse
from app.graph.batch_graph import batch_post_graph
from app.graph.batch_state import BatchPostState
from typing import Dict
import uuid

router = APIRouter()

# In-memory storage for batch sessions (use Redis in production)
batch_sessions: Dict[str, BatchPostState] = {}


@router.post("/start")
def start_batch_generation(request: StartBatchRequest):
    """Start sequential batch post generation"""
    try:
        # Create initial state
        batch_id = str(uuid.uuid4())
        initial_state: BatchPostState = {
            "topic": request.topic,
            "total_posts": request.post_count,
            "current_post_number": 1,
            "user_id": request.user_id,
            "current_content": None,
            "current_post_id": None,
            "approved": None,
            "feedback": None,
            "regeneration_count": 0,
            "approved_queue": [],
            "start_time": request.start_time,
            "interval_hours": request.interval_minutes / 60,  # Convert minutes to hours
            "batch_complete": False,
            "error": None
        }
        
        # Run graph to generate first post
        result = batch_post_graph.invoke(initial_state)
        
        # Store session
        batch_sessions[batch_id] = result
        
        print(f"Created batch session: {batch_id}")
        print(f"Total sessions: {len(batch_sessions)}")
        
        return {
            "batch_id": batch_id,
            "current_post_number": result['current_post_number'],
            "total_posts": result['total_posts'],
            "current_content": result['current_content'],
            "status": "waiting_approval"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/approve")
def approve_batch_post(request: BatchApprovalRequest):
    """Approve or reject current post in batch"""
    try:
        print(f"Available batch sessions: {list(batch_sessions.keys())}")
        print(f"Requested batch_id: {request.batch_id}")
        
        if request.batch_id not in batch_sessions:
            raise HTTPException(status_code=404, detail=f"Batch session not found. Available: {list(batch_sessions.keys())}")
        
        state = batch_sessions[request.batch_id]
        
        # Update approval status
        state['approved'] = request.approved
        state['feedback'] = request.feedback
        
        # Manually execute the approval flow
        from app.graph.batch_nodes import handle_approval_node, handle_rejection_node, generate_post_node, schedule_queue_node
        
        if request.approved:
            # Handle approval - add to queue
            state = handle_approval_node(state)
            
            # Check if batch is complete
            if state['batch_complete']:
                # Schedule all posts
                state = schedule_queue_node(state)
                status = "complete"
            else:
                # Generate next post
                state = generate_post_node(state)
                status = "waiting_approval"
        else:
            # Handle rejection - regenerate
            state = handle_rejection_node(state)
            state = generate_post_node(state)
            status = "waiting_approval"
        
        # Update session
        batch_sessions[request.batch_id] = state
        
        return {
            "batch_id": request.batch_id,
            "current_post_number": state['current_post_number'],
            "total_posts": state['total_posts'],
            "current_content": state.get('current_content'),
            "approved_count": len(state['approved_queue']),
            "status": status,
            "error": state.get('error'),
            "message": "Batch complete! All posts scheduled." if state['batch_complete'] else None
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status/{batch_id}")
def get_batch_status(batch_id: str):
    """Get current status of batch generation"""
    if batch_id not in batch_sessions:
        raise HTTPException(status_code=404, detail="Batch session not found")
    
    state = batch_sessions[batch_id]
    
    if state['batch_complete']:
        status = "complete"
    elif state.get('error'):
        status = "error"
    elif state['current_content']:
        status = "waiting_approval"
    else:
        status = "generating"
    
    return BatchStatusResponse(
        batch_id=batch_id,
        current_post_number=state['current_post_number'],
        total_posts=state['total_posts'],
        current_content=state.get('current_content'),
        approved_count=len(state['approved_queue']),
        status=status,
        error=state.get('error')
    )


@router.get("/queue/{batch_id}")
def get_approved_queue(batch_id: str):
    """Get all approved posts in the queue"""
    if batch_id not in batch_sessions:
        raise HTTPException(status_code=404, detail="Batch session not found")
    
    state = batch_sessions[batch_id]
    
    return {
        "batch_id": batch_id,
        "approved_posts": [
            {
                "order": post.order,
                "content": post.content,
                "post_id": post.post_id
            }
            for post in state['approved_queue']
        ],
        "total_approved": len(state['approved_queue']),
        "total_posts": state['total_posts']
    }
