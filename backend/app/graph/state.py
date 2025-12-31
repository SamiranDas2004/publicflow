from typing import TypedDict, List, Optional
from pydantic import BaseModel


class PostContent(BaseModel):
    text: str
    platform: str
    hashtags: List[str] = []
    mentions: List[str] = []


class AgentState(TypedDict):
    user_content: str
    platform: str
    needs_user_data: bool
    user_context: Optional[str]
    generated_content: Optional[PostContent]
    approved: Optional[bool]
    feedback: Optional[str]
    regeneration_count: int
    posted: bool
    user_id: Optional[str]