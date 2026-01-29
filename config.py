"""
Configuration module for the Flask application.
Loads environment variables from .env file.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration class."""
    
    # MongoDB Configuration
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/video_app")
    
    # JWT Configuration
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change-this-in-production")
    JWT_ACCESS_TOKEN_EXPIRES = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES", 3600))  # 1 hour default
    
    # Flask Configuration
    DEBUG = os.getenv("FLASK_DEBUG", "False").lower() == "true"
    
    @classmethod
    def validate(cls):
        """Validate that required configuration is present."""
        missing = []
        
        if cls.JWT_SECRET_KEY == "change-this-in-production":
            missing.append("JWT_SECRET_KEY")
        
        if "localhost" in cls.MONGO_URI:
            print("⚠️  Warning: Using default MongoDB URI. Set MONGO_URI in .env for production.")
        
        if missing:
            print(f"⚠️  Warning: Missing recommended environment variables: {', '.join(missing)}")
        
        return len(missing) == 0
