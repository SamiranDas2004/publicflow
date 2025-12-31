from sqlalchemy import Column, String, Text, DateTime, Boolean, Integer, Float, Enum, JSON, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database.connection import Base
import enum


class PlatformEnum(enum.Enum):
    linkedin = "linkedin"


class PostStatusEnum(enum.Enum):
    pending_approval = "pending_approval"
    approved = "approved"
    rejected = "rejected"
    posted = "posted"


class DataTypeEnum(enum.Enum):
    skill = "skill"
    experience = "experience"
    preference = "preference"
    personal_info = "personal_info"


class ScheduledStatusEnum(enum.Enum):
    scheduled = "scheduled"
    posted = "posted"
    cancelled = "cancelled"
    failed = "failed"


class User(Base):
    __tablename__ = "users"
    
    id = Column(String(255), primary_key=True)
    email = Column(String(255), unique=True)
    name = Column(String(255))
    password_hash = Column(String(255))
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    name_space_id = Column(String(255))
    
    # LinkedIn OAuth
    linkedin_access_token = Column(Text)
    linkedin_user_id = Column(String(255))
    linkedin_connected_at = Column(DateTime)
    
    # Twitter OAuth
    twitter_access_token = Column(Text)
    twitter_access_token_secret = Column(Text)
    twitter_user_id = Column(String(255))
    twitter_connected_at = Column(DateTime)
    
    # Relationships
    posts = relationship("Post", back_populates="user", cascade="all, delete-orphan")
    user_data = relationship("UserData", back_populates="user", cascade="all, delete-orphan")
    audio_recordings = relationship("AudioRecording", back_populates="user", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="user", cascade="all, delete-orphan")

class Post(Base):
    __tablename__ = "posts"
    
    id = Column(String(255), primary_key=True)
    user_id = Column(String(255), ForeignKey("users.id"), nullable=False)
    user_content = Column(Text, nullable=False)
    platform = Column(Enum(PlatformEnum), nullable=False)
    generated_content = Column(Text)
    hashtags = Column(JSON)
    mentions = Column(JSON)
    status = Column(Enum(PostStatusEnum), default=PostStatusEnum.pending_approval)
    needs_user_data = Column(Boolean, default=False)
    regeneration_count = Column(Integer, default=0)
    feedback = Column(Text)
    posted_at = Column(DateTime)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="posts")


class UserData(Base):
    __tablename__ = "user_data"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(255), ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    data_type = Column(Enum(DataTypeEnum), nullable=False)
    meta_data = Column(JSON)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="user_data")


class OAuthState(Base):
    __tablename__ = "oauth_states"
    
    state = Column(String(255), primary_key=True)
    user_id = Column(String(255), ForeignKey("users.id"), nullable=False)
    platform = Column(Enum(PlatformEnum), nullable=False)
    oauth_data = Column(JSON)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=func.now())


class ScheduledPost(Base):
    __tablename__ = "scheduled_posts"
    
    id = Column(String(255), primary_key=True)
    user_id = Column(String(255), ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    platform = Column(Enum(PlatformEnum), nullable=False)
    scheduled_time = Column(DateTime, nullable=False)
    status = Column(Enum(ScheduledStatusEnum), default=ScheduledStatusEnum.scheduled)
    task_id = Column(String(255))
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())


class Document(Base):
    __tablename__ = "documents"
    
    id = Column(String(255), primary_key=True)
    user_id = Column(String(255), ForeignKey("users.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    file_size = Column(Integer, nullable=False)
    file_type = Column(String(100), nullable=False)
    chunks_count = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="documents") # type: ignore


    

class AudioRecording(Base):
    __tablename__ = "audio_recordings"
    
    id = Column(String(255), primary_key=True)
    user_id = Column(String(255), ForeignKey("users.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    file_size = Column(Integer, nullable=False)
    file_type = Column(String(100), nullable=False)
    audio_url = Column(String(255), nullable=False)
    transcribed_text = Column(Text, nullable=False)
    duration = Column(Float, nullable=False) # in seconds
    chunks_count = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    user = relationship("User", back_populates="audio_recordings") # type: ignore   
    # Relationships