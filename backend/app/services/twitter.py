import tweepy
from app.core.config import settings
from app.services.auth import get_user_twitter_tokens


def post_to_twitter(content: str, user_id: str):
    """Post content to Twitter using OAuth 2.0"""
    try:
        print(f"Posting to Twitter with OAuth 2.0...")
        
        # Use OAuth 2.0 with Client ID and Secret (required for Free tier posting)
        client = tweepy.Client(
            client_id=settings.TWITTER_CLIENT_ID,
            client_secret=settings.TWITTER_CLIENT_SECRET,
            # Also include OAuth 1.0a for backward compatibility
            consumer_key=settings.TWITTER_API_KEY,
            consumer_secret=settings.TWITTER_API_SECRET,
            access_token=settings.TWITTER_ACCESS_TOKEN,
            access_token_secret=settings.TWITTER_ACCESS_TOKEN_SECRET,
            wait_on_rate_limit=True
        )
        
        # Post tweet using v2 API
        response = client.create_tweet(text=content)
        
        print(f"Tweet posted successfully! ID: {response.data['id']}")
        
        return {
            "success": True,
            "tweet_id": response.data["id"],
            "message": "Posted to Twitter successfully"
        }
        
    except Exception as e:
        error_msg = str(e)
        print(f"Twitter API Error: {error_msg}")
        
        # Provide helpful error messages
        if "403" in error_msg or "forbidden" in error_msg.lower():
            error_msg = "Twitter API Error: Make sure your app has 'Read and Write' permissions enabled in Developer Portal, then regenerate your tokens."
        elif "401" in error_msg or "unauthorized" in error_msg.lower():
            error_msg = "Twitter API Error: Invalid credentials. Regenerate your Access Token and Secret after enabling Read+Write permissions."
        
        return {
            "success": False,
            "error": error_msg
        }