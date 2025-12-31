import requests
import secrets
from urllib.parse import urlencode
from app.core.config import settings
from app.models.user import User
from typing import Dict, Optional

# Simple in-memory storage (use database in production)
users_db: Dict[str, User] = {}
auth_states: Dict[str, str] = {}  # state -> user_id mapping


def generate_linkedin_auth_url(user_id: str) -> str:
    """Generate LinkedIn OAuth authorization URL"""
    state = secrets.token_urlsafe(32)
    auth_states[state] = user_id
    
    params = {
        'response_type': 'code',
        'client_id': settings.LINKEDIN_CLIENT_ID,
        'redirect_uri': settings.LINKEDIN_REDIRECT_URI,
        'state': state,
        'scope': 'openid profile email w_member_social'  # OpenID Connect + posting permissions
    }
    
    auth_url = f"https://www.linkedin.com/oauth/v2/authorization?{urlencode(params)}"
    return auth_url


def exchange_code_for_token(code: str, state: str) -> Dict:
    """Exchange authorization code for access token"""
    from app.database.connection import SessionLocal
    from app.database.models import User as DBUser
    from datetime import datetime
    
    try:
        # Verify state
        if state not in auth_states:
            return {"success": False, "error": "Invalid state parameter"}
        
        user_id = auth_states[state]
        
        # Exchange code for token
        token_url = "https://www.linkedin.com/oauth/v2/accessToken"
        data = {
            'grant_type': 'authorization_code',
            'code': code,
            'client_id': settings.LINKEDIN_CLIENT_ID,
            'client_secret': settings.LINKEDIN_CLIENT_SECRET,
            'redirect_uri': settings.LINKEDIN_REDIRECT_URI
        }
        
        response = requests.post(token_url, data=data)
        token_data = response.json()
        
        if 'access_token' not in token_data:
            return {"success": False, "error": "Failed to get access token"}
        
        access_token = token_data['access_token']
        
        # Get user profile info using new API
        profile_url = "https://api.linkedin.com/v2/userinfo"
        headers = {'Authorization': f'Bearer {access_token}'}
        profile_response = requests.get(profile_url, headers=headers)
        profile_data = profile_response.json()
        
        linkedin_user_id = profile_data.get('sub')
        
        # Store in database
        db = SessionLocal()
        try:
            db_user = db.query(DBUser).filter(DBUser.id == user_id).first()
            if db_user:
                db_user.linkedin_access_token = access_token
                db_user.linkedin_user_id = linkedin_user_id
                db_user.linkedin_connected_at = datetime.utcnow()
                db.commit()
        finally:
            db.close()
        
        # Store in memory cache
        if user_id not in users_db:
            users_db[user_id] = User(id=user_id)
        users_db[user_id].linkedin_access_token = access_token
        users_db[user_id].linkedin_user_id = linkedin_user_id
        
        # Clean up state
        del auth_states[state]
        
        return {
            "success": True,
            "message": "LinkedIn connected successfully",
            "user_id": user_id
        }
        
    except Exception as e:
        return {"success": False, "error": str(e)}


def get_user_linkedin_token(user_id: str) -> Optional[str]:
    """Get user's LinkedIn access token"""
    from app.database.connection import SessionLocal
    from app.database.models import User as DBUser
    
    # Try in-memory first
    user = users_db.get(user_id)
    if user and user.linkedin_access_token:
        return user.linkedin_access_token
    
    # Check database
    db = SessionLocal()
    try:
        db_user = db.query(DBUser).filter(DBUser.id == user_id).first()
        if db_user and db_user.linkedin_access_token:
            return db_user.linkedin_access_token
    finally:
        db.close()
    
    return None


def create_or_get_user(user_id: str) -> User:
    """Create or get user from storage"""
    if user_id not in users_db:
        users_db[user_id] = User(id=user_id)
    return users_db[user_id]
