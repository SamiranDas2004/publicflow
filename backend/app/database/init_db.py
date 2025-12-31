from app.database.connection import engine, Base
from app.database.models import User, Post, UserData, OAuthState, ScheduledPost


def create_tables():
    """Create all database tables"""
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")


if __name__ == "__main__":
    create_tables()