"""
Video Routes for API-First Video App.
Implements the YouTube Wrapper Strategy - never exposes raw youtube_id in dashboard.
"""

from flask import Blueprint, jsonify, current_app
from flask_jwt_extended import jwt_required
from bson import ObjectId

from models import Video


# Initialize Blueprint
video_bp = Blueprint("video", __name__)


@video_bp.route("/dashboard", methods=["GET"])
def get_dashboard():
    """
    Get video dashboard listing.
    
    SECURITY: This endpoint intentionally EXCLUDES youtube_id.
    The mobile app should never see raw YouTube URLs in the listing.
    
    Returns:
        200: List of videos with safe fields only
        500: Database error
    """
    # Get database from app context
    db = current_app.db
    if db is None:
        return jsonify({"error": "Database connection unavailable"}), 500
    
    # Fetch all active videos
    videos = Video.get_all_active(db)
    
    # Transform data - STRICTLY exclude youtube_id
    safe_videos = []
    for video in videos:
        safe_video = {
            "_id": str(video["_id"]),
            "title": video["title"],
            "description": video.get("description", ""),
            "thumbnail_url": video.get("thumbnail_url", "")
        }
        # CRITICAL: youtube_id is intentionally NOT included
        safe_videos.append(safe_video)
    
    return jsonify({
        "videos": safe_videos,
        "count": len(safe_videos)
    }), 200


@video_bp.route("/video/<video_id>/stream", methods=["GET"])
@jwt_required()
def get_stream_url(video_id):
    """
    Get embed-safe stream URL for a specific video.
    
    This is the "YouTube Wrapper Strategy" - the actual youtube_id
    is only exposed as an embed URL when the user requests playback.
    
    Headers:
        Authorization: Bearer <access_token>
    
    Args:
        video_id: MongoDB ObjectId of the video
    
    Returns:
        200: Stream URL for video playback
        401: Unauthorized (missing/invalid JWT)
        404: Video not found
    """
    # Get database from app context
    db = current_app.db
    if db is None:
        return jsonify({"error": "Database connection unavailable"}), 500
    
    # Validate video_id format
    try:
        ObjectId(video_id)
    except Exception:
        return jsonify({"error": "Invalid video ID format"}), 400
    
    # Fetch video by ID
    video = Video.get_by_id(db, video_id)
    if not video:
        return jsonify({"error": "Video not found"}), 404
    
    # Construct embed-safe URL (YouTube Wrapper Strategy)
    youtube_id = video.get("youtube_id")
    if not youtube_id:
        return jsonify({"error": "Video source unavailable"}), 500
    
    stream_url = f"https://www.youtube.com/embed/{youtube_id}"
    
    return jsonify({
        "stream_url": stream_url,
        "title": video["title"]
    }), 200
