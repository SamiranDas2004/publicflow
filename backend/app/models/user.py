from pydantic import BaseModel
from typing import Optional


class User(BaseModel):
    id: str
    email: Optional[str] = None
    linkedin_access_token: Optional[str] = None
    linkedin_user_id: Optional[str] = None


class LinkedInAuthRequest(BaseModel):
    code: str
    state: str


class LinkedInAuthResponse(BaseModel):
    success: bool
    message: str
    user_id: Optional[str] = None


