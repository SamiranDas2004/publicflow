from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class GenerateBulkPostsRequest(BaseModel):
    topic: str
    post_count: int
    user_id: str


class SchedulePostRequest(BaseModel):
    posts: List[dict]  # List of {content, scheduled_time}
    user_id: str


class ScheduledPostResponse(BaseModel):
    schedule_id: str
    scheduled_posts: List[dict]
    message: str


class CancelScheduleRequest(BaseModel):
    post_id: str


class UpdatePostContentRequest(BaseModel):
    post_id: str
    new_content: str
