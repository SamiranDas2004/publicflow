import re
from typing import Dict, List


def format_for_platform(content: str, platform: str) -> Dict:
    """Format content for LinkedIn"""
    return format_for_linkedin(content)


def format_for_linkedin(content: str) -> Dict:
    """Format content for LinkedIn (3000 char limit)"""
    # LinkedIn allows longer content
    if len(content) > 3000:
        content = content[:2997] + "..."
    
    return {
        "text": content,
        "hashtags": extract_hashtags(content),
        "mentions": extract_mentions(content)
    }


def extract_hashtags(text: str) -> List[str]:
    """Extract hashtags from text"""
    return re.findall(r'#\w+', text)


def extract_mentions(text: str) -> List[str]:
    """Extract mentions from text"""
    return re.findall(r'@\w+', text)