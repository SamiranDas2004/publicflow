from fastapi import APIRouter, HTTPException
from datetime import datetime
from pydantic import BaseModel
from app.services.scheduler import schedule_post, cancel_scheduled_post

router = APIRouter()


class ScheduleRequest(BaseModel):
    content: str
    platform: str
    scheduled_time: datetime


class CancelRequest(BaseModel):
    task_id: str


@router.post("/schedule")
def schedule_post_endpoint(request: ScheduleRequest):
    """Schedule a post for later"""
    result = schedule_post(
        content=request.content,
        platform=request.platform,
        scheduled_time=request.scheduled_time
    )
    
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["error"])
    
    return result


@router.delete("/cancel")
def cancel_post_endpoint(request: CancelRequest):
    """Cancel a scheduled post"""
    result = cancel_scheduled_post(request.task_id)
    
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["error"])
    
    return result