from pydantic import BaseModel, EmailStr
from typing import Optional


class UserSignupRequest(BaseModel):
    email: EmailStr
    password: str
    name: Optional[str] = None


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: str
    email: str
    name: Optional[str] = None
    linkedin_connected: bool = False


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse