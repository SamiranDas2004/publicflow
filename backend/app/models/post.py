from pydantic import BaseModel, field_validator
from typing import List, Optional, Literal


class PostRequest(BaseModel):
    topic: str
    platform: Optional[Literal["linkedin"]] = "linkedin"
    user_id: Optional[str] = "default_user"
    
    @field_validator('platform')
    @classmethod
    def validate_platform(cls, v):
        if v and v.lower() in ['linkdin', 'linkedln']:
            return 'linkedin'
        return v


class PostResponse(BaseModel):
    post_id: str
    content: str
    platform: str
    hashtags: List[str]
    mentions: List[str]
    status: str


class ApprovalRequest(BaseModel):
    approved: bool
    feedback: Optional[str] = None
