from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from app.memory.vector_store import get_vector_store
from langchain_core.documents import Document

router = APIRouter()


class UserDataRequest(BaseModel):
    content: str
    data_type: str  # "skill", "experience", "preference", "personal_info"
    metadata: Optional[dict] = {}


class UserDataResponse(BaseModel):
    message: str
    stored_items: int


@router.post("/add", response_model=UserDataResponse)
def add_user_data(request: UserDataRequest):
    """Add user personal data to vector store"""
    try:
        vector_store = get_vector_store()
        
        # Create document with metadata
        doc = Document(
            page_content=request.content,
            metadata={
                "type": "user_data",
                "data_type": request.data_type,
                **request.metadata
            }
        )
        
        vector_store.add_documents([doc])
        
        return UserDataResponse(
            message=f"User {request.data_type} data added successfully",
            stored_items=1
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/bulk-add")
def add_bulk_user_data(requests: List[UserDataRequest]):
    """Add multiple user data items at once"""
    try:
        vector_store = get_vector_store()
        
        docs = []
        for req in requests:
            doc = Document(
                page_content=req.content,
                metadata={
                    "type": "user_data",
                    "data_type": req.data_type,
                    **req.metadata
                }
            )
            docs.append(doc)
        
        vector_store.add_documents(docs)
        
        return UserDataResponse(
            message=f"Added {len(docs)} user data items successfully",
            stored_items=len(docs)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search")
def search_user_data(query: str, limit: int = 5):
    """Search user data in vector store"""
    try:
        vector_store = get_vector_store()
        docs = vector_store.similarity_search(query, k=limit)
        
        return {
            "query": query,
            "results": [
                {
                    "content": doc.page_content,
                    "metadata": doc.metadata
                }
                for doc in docs
                if doc.metadata.get("type") == "user_data"
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))