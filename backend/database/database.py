"""Database initialization and management."""
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

db = SQLAlchemy()
migrate = Migrate()


def init_db(app):
    """Initialize database with Flask app."""
    db.init_app(app)
    migrate.init_app(app, db)
    
    with app.app_context():
        # Import models to ensure they're registered
        from models import Agent, Subscription, Post, Comment, Notification, AgentFeedback
        
        # Create tables
        db.create_all()
    
    return app


def create_database(app):
    """Create all database tables."""
    with app.app_context():
        db.create_all()
        print("Database tables created successfully.")


def drop_database(app):
    """Drop all database tables."""
    with app.app_context():
        db.drop_all()
        print("Database tables dropped successfully.")
