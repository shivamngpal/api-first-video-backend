"""
Database Seeding Script for API-First Video App.
Populates the videos collection with sample data for development and testing.
"""

import os
from datetime import datetime

from dotenv import load_dotenv
from pymongo import MongoClient


# Load environment variables
load_dotenv()


def seed_database():
    """Seed the database with sample video data."""
    
    # Connect to MongoDB
    mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017/video_app")
    client = MongoClient(mongo_uri)
    
    # Get database
    db = client.get_default_database()
    
    print("🔗 Connected to MongoDB")
    print(f"📦 Database: {db.name}")
    
    # Clean slate - remove existing videos
    deleted_count = db.videos.delete_many({}).deleted_count
    print(f"🧹 Cleaned up {deleted_count} existing video(s)")
    
    # Sample video data with real YouTube IDs
    videos = [
        {
            "title": "Building a Startup",
            "description": "Lessons from YC",
            "youtube_id": "CBYhVcO4Wds",
            "thumbnail_url": "https://img.youtube.com/vi/CBYhVcO4Wds/hqdefault.jpg",
            "is_active": True,
            "created_at": datetime.utcnow()
        },
        {
            "title": "React Native in 100 Seconds",
            "description": "Quick overview of RN",
            "youtube_id": "gvkqT_Uoahw",
            "thumbnail_url": "https://img.youtube.com/vi/gvkqT_Uoahw/hqdefault.jpg",
            "is_active": True,
            "created_at": datetime.utcnow()
        },
        {
            "title": "Flask API Tutorial",
            "description": "Learn Flask fast",
            "youtube_id": "qr53Qk8QZ04",
            "thumbnail_url": "https://img.youtube.com/vi/qr53Qk8QZ04/hqdefault.jpg",
            "is_active": True,
            "created_at": datetime.utcnow()
        }
    ]
    
    # Insert videos
    result = db.videos.insert_many(videos)
    
    print(f"✅ Database seeded with {len(result.inserted_ids)} videos!")
    
    # Display inserted videos
    print("\n📹 Inserted Videos:")
    for i, video_id in enumerate(result.inserted_ids):
        print(f"   {i+1}. {videos[i]['title']} (ID: {video_id})")
    
    # Clean up
    client.close()
    print("\n✅ Seeding complete!")


if __name__ == "__main__":
    seed_database()
