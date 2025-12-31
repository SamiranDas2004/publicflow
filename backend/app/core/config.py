from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "AI Social Media Agent"
    OPENROUTER_API_KEY: str | None = None
    GROQ_API_KEY: str | None = None
    
    # Pinecone
    PINECONE_API_KEY: str | None = None
    PINECONE_INDEX: str = "plutochat"
    
    # Cloudinary
    CLOUDINARY_CLOUD_NAME: str | None = None
    CLOUDINARY_API_KEY: str | None = None
    CLOUDINARY_API_SECRET: str | None = None
    
    # Twitter API credentials
    TWITTER_BEARER_TOKEN: str | None = None
    TWITTER_API_KEY: str | None = None
    TWITTER_API_SECRET: str | None = None
    TWITTER_ACCESS_TOKEN: str | None = None
    TWITTER_ACCESS_TOKEN_SECRET: str | None = None
    TWITTER_CLIENT_ID: str | None = None
    TWITTER_CLIENT_SECRET: str | None = None
    
    # LinkedIn OAuth credentials
    LINKEDIN_CLIENT_ID: str | None = None
    LINKEDIN_CLIENT_SECRET: str | None = None
    LINKEDIN_REDIRECT_URI: str = "http://localhost:8000/auth/linkedin/callback"
    
    # Database
    DATABASE_URL: str = "sqlite:///./publicflow.db"
    
    # Redis for scheduling
    REDIS_URL: str = "redis://localhost:6379"
    
    # JWT
    JWT_SECRET: str | None = None

    class Config:
        env_file = ".env"


settings = Settings()
