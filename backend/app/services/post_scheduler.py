from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.jobstores.memory import MemoryJobStore
from datetime import datetime, timedelta
from typing import List, Dict
import uuid
import logging
import pytz
from app.services.linkedin import post_to_linkedin
from app.database.connection import SessionLocal
from app.database.models import ScheduledPost, ScheduledStatusEnum

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# Initialize scheduler for cron job with IST timezone
jobstores = {'default': MemoryJobStore()}
IST = pytz.timezone('Asia/Kolkata')
scheduler = BackgroundScheduler(jobstores=jobstores, timezone=IST)
scheduler.start()


def check_and_post_scheduled_posts():
    """Cron job: Check for posts due within 2 minutes and post them"""
    logger.info("[CRON] Starting scheduled post check")
    db = SessionLocal()
    try:
        now = datetime.now(IST).replace(tzinfo=None)  # Remove timezone for DB comparison
        two_minutes_later = now + timedelta(minutes=2)
        logger.info(f"[CRON] Checking for posts between {now} (IST) and {two_minutes_later} (IST)")
        
        # Find posts scheduled within next 2 minutes
        due_posts = db.query(ScheduledPost).filter(
            ScheduledPost.status == ScheduledStatusEnum.scheduled,
            ScheduledPost.scheduled_time <= two_minutes_later,
            ScheduledPost.scheduled_time >= now
        ).all()
        
        logger.info(f"[CRON] Found {len(due_posts)} posts due for posting")
        
        # Debug: Log all scheduled posts to see what's in DB
        all_scheduled = db.query(ScheduledPost).filter(
            ScheduledPost.status == ScheduledStatusEnum.scheduled
        ).all()
        logger.info(f"[DEBUG] Total scheduled posts in DB: {len(all_scheduled)}")
        for p in all_scheduled:
            logger.info(f"[DEBUG] Post {p.id}: scheduled_time={p.scheduled_time}, now={now}, diff={(p.scheduled_time - now).total_seconds()/60:.1f} minutes")
        
        for post in due_posts:
            logger.info(f"[POST] Processing post_id={post.id}, user_id={post.user_id}, scheduled_time={post.scheduled_time}")
            
            try:
                # Post to LinkedIn
                result = post_to_linkedin(post.content, post.user_id)
                logger.info(f"[POST] LinkedIn API response for post_id={post.id}: {result}")
                
                # Update status
                if result["success"]:
                    post.status = ScheduledStatusEnum.posted
                    logger.info(f"[SUCCESS] Posted post_id={post.id} to LinkedIn")
                else:
                    post.status = ScheduledStatusEnum.failed
                    logger.error(f"[FAILED] Post post_id={post.id} failed: {result.get('error')}")
                
                db.commit()
                logger.info(f"[DB] Updated status for post_id={post.id} to {post.status.value}")
                
            except Exception as post_error:
                logger.error(f"[ERROR] Exception posting post_id={post.id}: {str(post_error)}", exc_info=True)
                post.status = ScheduledStatusEnum.failed
                db.commit()
            
    except Exception as e:
        logger.error(f"[CRON ERROR] Error in check_and_post_scheduled_posts: {str(e)}", exc_info=True)
    finally:
        db.close()
        logger.info("[CRON] Completed scheduled post check")


# Schedule cron job to run every minute
scheduler.add_job(
    check_and_post_scheduled_posts,
    'interval',
    minutes=1,
    id='post_checker'
)

logger.info("[SCHEDULER] Cron job started: Checking for scheduled posts every minute")


def schedule_multiple_posts(
    posts_data: List[tuple],  # List of (content, scheduled_time)
    user_id: str
) -> Dict:
    """Save posts to database - cron job will post them"""
    logger.info(f"[SCHEDULE] Scheduling {len(posts_data)} posts for user_id={user_id}")
    try:
        db = SessionLocal()
        scheduled_posts = []
        
        for idx, (content, scheduled_time_str) in enumerate(posts_data):
            from dateutil import parser
            post_time = parser.parse(scheduled_time_str)
            
            post_id = str(uuid.uuid4())
            logger.info(f"[SCHEDULE] Post {idx+1}/{len(posts_data)}: post_id={post_id}, scheduled_time={post_time}")
            
            scheduled_post = ScheduledPost(
                id=post_id,
                user_id=user_id,
                content=content,
                platform="linkedin",
                scheduled_time=post_time,
                status=ScheduledStatusEnum.scheduled
            )
            db.add(scheduled_post)
            
            scheduled_posts.append({
                "post_id": post_id,
                "content": content,
                "scheduled_time": post_time.isoformat(),
                "status": "scheduled"
            })
        
        db.commit()
        logger.info(f"[SCHEDULE] Successfully saved {len(scheduled_posts)} posts to database")
        db.close()
        
        return {
            "success": True,
            "scheduled_posts": scheduled_posts,
            "message": f"Successfully scheduled {len(scheduled_posts)} posts"
        }
        
    except Exception as e:
        logger.error(f"[SCHEDULE ERROR] Failed to schedule posts: {str(e)}", exc_info=True)
        return {
            "success": False,
            "error": str(e)
        }


def cancel_scheduled_post(post_id: str) -> Dict:
    """Cancel a scheduled post"""
    logger.info(f"[CANCEL] Attempting to cancel post_id={post_id}")
    try:
        db = SessionLocal()
        try:
            scheduled_post = db.query(ScheduledPost).filter(ScheduledPost.id == post_id).first()
            if scheduled_post:
                logger.info(f"[CANCEL] Found post_id={post_id}, current status={scheduled_post.status.value}")
                scheduled_post.status = ScheduledStatusEnum.cancelled
                db.commit()
                logger.info(f"[CANCEL] Successfully cancelled post_id={post_id}")
            else:
                logger.warning(f"[CANCEL] Post not found: post_id={post_id}")
        finally:
            db.close()
        
        return {"success": True, "message": "Scheduled post cancelled"}
    except Exception as e:
        logger.error(f"[CANCEL ERROR] Failed to cancel post_id={post_id}: {str(e)}", exc_info=True)
        return {"success": False, "error": str(e)}


def get_scheduled_posts(user_id: str) -> List[Dict]:
    """Get all scheduled posts for a user"""
    logger.info(f"[GET] Fetching scheduled posts for user_id={user_id}")
    db = SessionLocal()
    try:
        posts = db.query(ScheduledPost).filter(
            ScheduledPost.user_id == user_id,
            ScheduledPost.status == ScheduledStatusEnum.scheduled
        ).all()
        
        logger.info(f"[GET] Found {len(posts)} scheduled posts for user_id={user_id}")
        
        return [{
            "post_id": post.id,
            "content": post.content,
            "scheduled_time": post.scheduled_time.isoformat(),
            "status": post.status.value
        } for post in posts]
    finally:
        db.close()


def update_post_content(post_id: str, new_content: str) -> Dict:
    """Update content of a scheduled post"""
    logger.info(f"[UPDATE] Updating content for post_id={post_id}")
    try:
        db = SessionLocal()
        try:
            scheduled_post = db.query(ScheduledPost).filter(ScheduledPost.id == post_id).first()
            if not scheduled_post:
                logger.warning(f"[UPDATE] Post not found: post_id={post_id}")
                return {"success": False, "error": "Post not found"}
            
            if scheduled_post.status != ScheduledStatusEnum.scheduled:
                logger.warning(f"[UPDATE] Cannot edit post_id={post_id} with status={scheduled_post.status.value}")
                return {"success": False, "error": "Can only edit scheduled posts"}
            
            scheduled_post.content = new_content
            db.commit()
            logger.info(f"[UPDATE] Successfully updated content for post_id={post_id}")
            
            return {"success": True, "message": "Post content updated"}
        finally:
            db.close()
    except Exception as e:
        logger.error(f"[UPDATE ERROR] Failed to update post_id={post_id}: {str(e)}", exc_info=True)
        return {"success": False, "error": str(e)}
