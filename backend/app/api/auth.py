from fastapi import APIRouter, HTTPException, Query, Depends
from sqlalchemy.orm import Session
from app.models.user import LinkedInAuthRequest, LinkedInAuthResponse
from app.models.auth import UserSignupRequest, UserLoginRequest, TokenResponse, UserResponse
from app.database.models import User
from app.services.auth import (
    generate_linkedin_auth_url, 
    exchange_code_for_token
)
from app.services.user_auth import create_user, authenticate_user, get_user_by_email, create_access_token
from app.database.connection import get_db

router = APIRouter()


@router.get("/linkedin/connect")
def connect_linkedin(user_id: str = Query(..., description="User ID to connect LinkedIn account")):
    """Generate LinkedIn OAuth URL for user to authorize the app"""
    try:
        auth_url = generate_linkedin_auth_url(user_id)
        return {
            "auth_url": auth_url,
            "message": "Visit this URL to connect your LinkedIn account"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/linkedin/callback")
def linkedin_callback(
    code: str = Query(..., description="Authorization code from LinkedIn"),
    state: str = Query(..., description="State parameter for security")
):
    """Handle LinkedIn OAuth callback"""
    try:
        result = exchange_code_for_token(code, state)
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return LinkedInAuthResponse(
            success=True,
            message=result["message"],
            user_id=result["user_id"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/signup", response_model=TokenResponse)
def signup(request: UserSignupRequest, db: Session = Depends(get_db)):
    """User signup"""
    # Check if user already exists
    existing_user = get_user_by_email(db, request.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    user = create_user(db, request.email, request.password, request.name)
    
    # Create access token
    access_token = create_access_token(data={"sub": user.id})
    user.name_space_id = user.id  # Assign a default namespace ID   
    
    return TokenResponse(
        access_token=access_token,
        user=UserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            linkedin_connected=bool(user.linkedin_access_token)
        )
    )




@router.post("/login", response_model=TokenResponse)
def login(request: UserLoginRequest, db: Session = Depends(get_db)):
    """User login"""
    user = authenticate_user(db, request.email, request.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Create access token
    access_token = create_access_token(data={"sub": user.id})
    
    return TokenResponse(
        access_token=access_token,
        user=UserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            linkedin_connected=bool(user.linkedin_access_token)
        )
    )


@router.get("/user/{user_id}/status")
def get_user_connection_status(user_id: str, db: Session = Depends(get_db)):
    """Check if user has connected their social media accounts"""
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return {
                "user_id": user_id,
                "linkedin_connected": False
            }
        
        return {
            "user_id": user_id,
            "linkedin_connected": bool(user.linkedin_access_token)
        }
    except Exception as e:
        print(f"Error getting user status: {str(e)}")
        return {
            "user_id": user_id,
            "linkedin_connected": False
        }