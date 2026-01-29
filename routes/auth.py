"""
Authentication Routes for API-First Video App.
Handles user signup, login, and profile retrieval.
"""

from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
import bcrypt

from models import User


# Initialize Blueprint
auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/signup", methods=["POST"])
def signup():
    """
    Register a new user.
    
    Request Body:
        {
            "name": "John Doe",
            "email": "john@example.com",
            "password": "securepassword"
        }
    
    Returns:
        201: User created successfully
        400: Missing fields or email already exists
    """
    data = request.get_json()
    
    # Validate required fields
    if not data:
        return jsonify({"error": "Request body is required"}), 400
    
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    
    if not name or not email or not password:
        return jsonify({"error": "Name, email, and password are required"}), 400
    
    # Get database from app context
    db = current_app.db
    if db is None:
        return jsonify({"error": "Database connection unavailable"}), 500
    
    # Check if email already exists
    existing_user = User.find_by_email(db, email)
    if existing_user:
        return jsonify({"error": "Email already registered"}), 400
    
    # Hash the password
    password_hash = bcrypt.hashpw(
        password.encode("utf-8"), 
        bcrypt.gensalt()
    ).decode("utf-8")
    
    # Create user
    user_data = {
        "name": name,
        "email": email,
        "password_hash": password_hash
    }
    
    user_id = User.create(db, user_data)
    
    if user_id is None:
        return jsonify({"error": "Failed to create user"}), 500
    
    return jsonify({
        "message": "User created successfully",
        "user_id": str(user_id)
    }), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    """
    Authenticate user and return JWT token.
    
    Request Body:
        {
            "email": "john@example.com",
            "password": "securepassword"
        }
    
    Returns:
        200: Login successful with access_token
        400: Missing fields
        401: Invalid credentials
    """
    data = request.get_json()
    
    # Validate required fields
    if not data:
        return jsonify({"error": "Request body is required"}), 400
    
    email = data.get("email")
    password = data.get("password")
    
    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400
    
    # Get database from app context
    db = current_app.db
    if db is None:
        return jsonify({"error": "Database connection unavailable"}), 500
    
    # Find user by email
    user = User.find_by_email(db, email)
    if not user:
        return jsonify({"error": "Invalid email or password"}), 401
    
    # Verify password
    stored_hash = user.get("password_hash", "")
    if not bcrypt.checkpw(password.encode("utf-8"), stored_hash.encode("utf-8")):
        return jsonify({"error": "Invalid email or password"}), 401
    
    # Generate JWT token
    access_token = create_access_token(identity=str(user["_id"]))
    
    return jsonify({
        "message": "Login successful",
        "access_token": access_token,
        "user": {
            "id": str(user["_id"]),
            "name": user["name"],
            "email": user["email"]
        }
    }), 200


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_current_user():
    """
    Get current authenticated user's profile.
    
    Headers:
        Authorization: Bearer <access_token>
    
    Returns:
        200: User profile data
        401: Unauthorized (invalid/missing token)
        404: User not found
    """
    # Get user ID from JWT token
    user_id = get_jwt_identity()
    
    # Get database from app context
    db = current_app.db
    if db is None:
        return jsonify({"error": "Database connection unavailable"}), 500
    
    # Find user by ID
    user = User.find_by_id(db, user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    # Return user data (exclude password_hash)
    return jsonify({
        "id": str(user["_id"]),
        "name": user["name"],
        "email": user["email"],
        "created_at": user.get("created_at", "").isoformat() if user.get("created_at") else None
    }), 200
