from fastapi import APIRouter

router = APIRouter()

@router.post("/add")
def add_memory():
    return {
        "message": "Memory endpoint placeholder"
    }

@router.get("/search")
def search_memory():
    return {
        "message": "Search endpoint placeholder"
    }
