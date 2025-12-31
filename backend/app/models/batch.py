from pydantic import BaseModel
from typing import Optional, List


class StartBatchRequest(BaseModel):
    topic: str
    post_count: int
    start_time: str  # ISO format
    interval_minutes: int  # Minutes between posts
    user_id: str


class BatchApprovalRequest(BaseModel):
    batch_id: str
    approved: bool
    feedback: Optional[str] = None


class BatchStatusResponse(BaseModel):
    batch_id: str
    current_post_number: int
    total_posts: int
    current_content: Optional[str]
    approved_count: int
    status: str  # "generating", "waiting_approval", "complete", "error"
    error: Optional[str] = None
