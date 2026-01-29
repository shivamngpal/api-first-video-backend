"""
Main Flask Application Entry Point.
API-First Video App Backend.
"""

from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

from config import Config
from routes.auth import auth_bp
from routes.video import video_bp


def create_app():
    """Application factory pattern for Flask app creation."""
    
    # Initialize Flask app
    app = Flask(__name__)
    
    # Load configuration
    app.config["JWT_SECRET_KEY"] = Config.JWT_SECRET_KEY
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = Config.JWT_ACCESS_TOKEN_EXPIRES
    
    # Validate configuration
    Config.validate()
    
    # Initialize CORS - Allow all origins for development
    # In production, restrict to specific origins
    CORS(app, resources={
        r"/api/*": {
            "origins": "*",
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })
    
    # Initialize JWT Manager
    jwt = JWTManager(app)
    
    # Initialize MongoDB connection
    try:
        mongo_client = MongoClient(Config.MONGO_URI)
        # Test the connection
        mongo_client.admin.command('ping')
        db = mongo_client.get_default_database()
        app.db = db
        print("✅ MongoDB connection successful!")
    except ConnectionFailure as e:
        print(f"❌ MongoDB connection failed: {e}")
        app.db = None
    except Exception as e:
        print(f"❌ MongoDB setup error: {e}")
        app.db = None
    
    # Store mongo client for proper cleanup
    app.mongo_client = mongo_client if 'mongo_client' in locals() else None
    
    # ===========================================
    # ROUTES
    # ===========================================
    
    @app.route("/", methods=["GET"])
    def health_check():
        """
        Health Check Endpoint.
        Returns the status of the API and database connection.
        """
        db_status = "connected" if app.db is not None else "disconnected"
        
        return jsonify({
            "status": "healthy",
            "message": "API-First Video App Backend is running!",
            "version": "1.0.0",
            "database": db_status
        }), 200
    
    @app.route("/api/health", methods=["GET"])
    def api_health():
        """
        API Health Check Endpoint.
        Provides detailed health information for monitoring.
        """
        db_status = "connected" if app.db is not None else "disconnected"
        
        return jsonify({
            "status": "healthy",
            "service": "video-app-backend",
            "version": "1.0.0",
            "components": {
                "database": {
                    "status": db_status,
                    "type": "MongoDB"
                },
                "authentication": {
                    "status": "ready",
                    "type": "JWT"
                }
            }
        }), 200
    
    # ===========================================
    # REGISTER BLUEPRINTS
    # ===========================================
    
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(video_bp, url_prefix="/api")
    
    return app


# Create the application instance
app = create_app()


if __name__ == "__main__":
    print("🚀 Starting API-First Video App Backend...")
    print(f"📡 Server running on http://localhost:5000")
    app.run(host="0.0.0.0", port=5000, debug=Config.DEBUG)
