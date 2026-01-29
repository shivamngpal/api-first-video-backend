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
    
    # Sample video data with VERIFIED public YouTube IDs
    # Using popular, definitely available videos
    videos = [
        {
            "title": "Learn React in 30 Minutes",
            "description": "Quick React tutorial for beginners",
            "youtube_id": "hQAHSlTtcmY",  # Web Dev Simplified - React tutorial
            "thumbnail_url": "https://img.youtube.com/vi/hQAHSlTtcmY/hqdefault.jpg",
            "is_active": True,
            "created_at": datetime.utcnow()
        },
        {
            "title": "Python in 100 Seconds",
            "description": "Fast overview of Python programming",
            "youtube_id": "x7X9w_GIm1s",  # Fireship - Python in 100 seconds
            "thumbnail_url": "https://img.youtube.com/vi/x7X9w_GIm1s/hqdefault.jpg",
            "is_active": True,
            "created_at": datetime.utcnow()
        },
        {
            "title": "MongoDB in 100 Seconds",
            "description": "Quick intro to MongoDB NoSQL database",
            "youtube_id": "-bt_y4Loofg",  # Fireship - MongoDB in 100 seconds
            "thumbnail_url": "https://img.youtube.com/vi/-bt_y4Loofg/hqdefault.jpg",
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
        print(f"      YouTube: https://youtube.com/watch?v={videos[i]['youtube_id']}")
    
    # Clean up
    client.close()
    print("\n✅ Seeding complete!")


if __name__ == "__main__":
    seed_database()
