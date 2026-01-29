"""
MongoDB Data Models for API-First Video App.
These are helper classes that interact with MongoDB collections via PyMongo.
"""

from datetime import datetime
from bson import ObjectId


class User:
    """User model for authentication and user management."""
    
    COLLECTION = "users"
    
    @staticmethod
    def create(db, user_data):
        """
        Create a new user in the database.
        
        Args:
            db: MongoDB database instance
            user_data: Dictionary containing name, email, password_hash
            
        Returns:
            Inserted document _id or None if email already exists
        """
        # Validate required fields
        required_fields = ["name", "email", "password_hash"]
        for field in required_fields:
            if field not in user_data or not user_data[field]:
                raise ValueError(f"Missing required field: {field}")
        
        # Check if email already exists
        existing_user = db[User.COLLECTION].find_one({"email": user_data["email"]})
        if existing_user:
            return None  # Email already exists
        
        # Prepare user document
        user_doc = {
            "name": user_data["name"],
            "email": user_data["email"].lower().strip(),
            "password_hash": user_data["password_hash"],
            "created_at": user_data.get("created_at", datetime.utcnow())
        }
        
        # Insert into database
        result = db[User.COLLECTION].insert_one(user_doc)
        return result.inserted_id
    
    @staticmethod
    def find_by_email(db, email):
        """
        Find a user by their email address.
        
        Args:
            db: MongoDB database instance
            email: User's email address
            
        Returns:
            User document or None if not found
        """
        return db[User.COLLECTION].find_one({"email": email.lower().strip()})
    
    @staticmethod
    def find_by_id(db, user_id):
        """
        Find a user by their ObjectId.
        
        Args:
            db: MongoDB database instance
            user_id: String or ObjectId of the user
            
        Returns:
            User document or None if not found
        """
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
            return db[User.COLLECTION].find_one({"_id": user_id})
        except Exception:
            return None


class Video:
    """Video model for video content management."""
    
    COLLECTION = "videos"
    
    @staticmethod
    def create(db, video_data):
        """
        Create a new video document (used for seeding data).
        
        Args:
            db: MongoDB database instance
            video_data: Dictionary containing title, description, youtube_id, thumbnail_url
            
        Returns:
            Inserted document _id
        """
        video_doc = {
            "title": video_data["title"],
            "description": video_data.get("description", ""),
            "youtube_id": video_data["youtube_id"],
            "thumbnail_url": video_data.get("thumbnail_url", ""),
            "is_active": video_data.get("is_active", True),
            "created_at": video_data.get("created_at", datetime.utcnow())
        }
        
        result = db[Video.COLLECTION].insert_one(video_doc)
        return result.inserted_id
    
    @staticmethod
    def get_all_active(db):
        """
        Get all active videos from the database.
        
        Note: Returns FULL documents including youtube_id.
        Sensitive field filtering should be done in the API route layer.
        
        Args:
            db: MongoDB database instance
            
        Returns:
            List of active video documents
        """
        cursor = db[Video.COLLECTION].find({"is_active": True})
        return list(cursor)
    
    @staticmethod
    def get_by_id(db, video_id):
        """
        Get a specific video by its ObjectId.
        
        Args:
            db: MongoDB database instance
            video_id: String or ObjectId of the video
            
        Returns:
            Video document or None if not found
        """
        try:
            if isinstance(video_id, str):
                video_id = ObjectId(video_id)
            return db[Video.COLLECTION].find_one({"_id": video_id})
        except Exception:
            return None
