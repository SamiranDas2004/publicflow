from celery import Celery
from datetime import datetime
from app.core.config import settings
from app.services.linkedin import post_to_linkedin

# Initialize Celery
celery_app = Celery(
    "social_media_scheduler",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)


@celery_app.task
def post_content_task(content: str, platform: str):
    """Background task to post content"""
    if platform == "linkedin":
        return post_to_linkedin(content)
    else:
        return {"success": False, "error": "Unsupported platform"}


def schedule_post(content: str, platform: str, scheduled_time: datetime):
    """Schedule a post for later"""
    try:
        # Schedule the task
        result = post_content_task.apply_async(
            args=[content, platform],
            eta=scheduled_time
        )
        
        return {
            "success": True,
            "task_id": result.id,
            "scheduled_time": scheduled_time.isoformat(),
            "message": f"Post scheduled for {scheduled_time}"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def cancel_scheduled_post(task_id: str):
    """Cancel a scheduled post"""
    try:
        celery_app.control.revoke(task_id, terminate=True)
        return {"success": True, "message": "Scheduled post cancelled"}
    except Exception as e:
        return {"success": False, "error": str(e)}
