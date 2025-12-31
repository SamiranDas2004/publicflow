import requests
from app.services.auth import get_user_linkedin_token


def post_to_linkedin(content: str, user_id: str):
    """Post content to LinkedIn using user's access token (API v2)"""
    try:
        # Get user's LinkedIn access token
        access_token = get_user_linkedin_token(user_id)
        if not access_token:
            return {
                "success": False,
                "error": "User has not connected LinkedIn account"
            }
        
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "X-Restli-Protocol-Version": "2.0.0"
        }
        
        # Get user's LinkedIn profile ID using new userinfo endpoint
        profile_url = "https://api.linkedin.com/v2/userinfo"
        profile_response = requests.get(profile_url, headers=headers)
        
        if profile_response.status_code != 200:
            return {
                "success": False,
                "error": f"Failed to get user profile: {profile_response.text}"
            }
        
        profile_data = profile_response.json()
        author_urn = f"urn:li:person:{profile_data['sub']}"
        
        # Create post using UGC Posts API
        post_url = "https://api.linkedin.com/v2/ugcPosts"
        post_data = {
            "author": author_urn,
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {
                        "text": content
                    },
                    "shareMediaCategory": "NONE"
                }
            },
            "visibility": {
                "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
            }
        }
        
        # Make the post
        response = requests.post(post_url, json=post_data, headers=headers)
        
        if response.status_code == 201:
            post_id = response.headers.get('x-restli-id', 'unknown')
            return {
                "success": True,
                "post_id": post_id,
                "message": "Posted to LinkedIn successfully"
            }
        else:
            return {
                "success": False,
                "error": f"LinkedIn API error ({response.status_code}): {response.text}"
            }
            
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }