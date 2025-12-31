from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.health import router as health_router
from app.api.memory import router as memory_router
from app.api.post import router as post_router
from app.api.scheduler import router as scheduler_router
from app.api.schedule import router as schedule_router
from app.api.batch import router as batch_router
from app.api.user_data import router as user_data_router
from app.api.auth import router as auth_router
from app.api.search import router as search_router
from app.ai_training.upload import router as upload_router
from app.ai_training.voice import router as voice_router


# Create FastAPI app
app = FastAPI(
    title="AI Social Media Agent",
    description="LangGraph-powered social media content agent with human-in-the-loop",
    version="0.1.0",
)



# CORS (important for frontend later)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change to frontend domain later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
app.include_router(health_router, prefix="/health", tags=["Health"])
app.include_router(memory_router, prefix="/memory", tags=["Memory"])
app.include_router(post_router, prefix="/post", tags=["Post"])
app.include_router(scheduler_router, prefix="/scheduler", tags=["Scheduler"])
app.include_router(schedule_router, prefix="/schedule", tags=["Schedule"])
app.include_router(batch_router, prefix="/batch", tags=["Batch"])
app.include_router(user_data_router, prefix="/user-data", tags=["User Data"])
app.include_router(auth_router, prefix="/auth", tags=["Authentication"])
app.include_router(search_router, prefix="/search", tags=["Search"])
app.include_router(upload_router, prefix="/ai-training", tags=["AI Training"])
app.include_router(voice_router, prefix="/ai-training", tags=["Voice"])


# Root endpoint
@app.get("/")
def root():
    return {
        "message": "AI Social Media Agent backend is running 🚀"
    }
