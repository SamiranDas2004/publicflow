from typing import TypedDict, List, Optional
from dataclasses import dataclass


@dataclass
class QueuedPost:
    content: str
    order: int
    post_id: str


class BatchPostState(TypedDict):
    """State for sequential batch post generation"""
    topic: str
    total_posts: int
    current_post_number: int
    user_id: str
    
    # Current post being generated
    current_content: Optional[str]
    current_post_id: Optional[str]
    
    # Approval status
    approved: Optional[bool]
    feedback: Optional[str]
    regeneration_count: int
    
    # Queue of approved posts
    approved_queue: List[QueuedPost]
    
    # Scheduling info
    start_time: Optional[str]
    interval_hours: Optional[int]
    
    # Status
    batch_complete: bool
    error: Optional[str]
