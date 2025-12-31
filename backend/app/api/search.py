from fastapi import APIRouter, HTTPException, Depends, Header
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models import User
from app.utils.jwt_handler import decode_token
from app.ai_training.embaddings import create_embedding
from app.ai_training.pinecone_client import search_embeddings

router = APIRouter()

class SearchRequest(BaseModel):
    query: str
    top_k: int = 5

class SearchResult(BaseModel):
    id: str
    score: float
    metadata: dict

class SearchResponse(BaseModel):
    results: list[SearchResult]

def get_current_user(authorization: str = Header(...), db: Session = Depends(get_db)):
    """Extract user from JWT token"""
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    
    token = authorization.split(" ")[1]
    payload = decode_token(token)
    
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    
    user = db.query(User).filter(User.id == payload.get("sub")).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user

@router.post("/search", response_model=SearchResponse)
def search(request: SearchRequest, user: User = Depends(get_current_user)):
    """Search embeddings in user's namespace"""
    try:
        query_vector = create_embedding(request.query)
        namespace = user.name_space_id or user.id
        
        results = search_embeddings(query_vector, namespace, request.top_k)
        
        search_results = [
            SearchResult(
                id=match.id,
                score=match.score,
                metadata=match.metadata or {}
            )
            for match in results.matches
        ]
        
        return SearchResponse(results=search_results)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
