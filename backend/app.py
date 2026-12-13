"""Flask application entry point."""
import os
from flask import Flask, jsonify
from flask_cors import CORS
from config import get_config
from database import init_db
from models import Agent, Subscription, Post, Comment, Notification, AgentFeedback


def create_app(config_name='default'):
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config.from_object(get_config(config_name))
    
    # Initialize CORS
    CORS(app)
    
    # Initialize database
    init_db(app)
    
    # Import and register blueprints
    from routes.agent_routes import agent_bp
    from routes.post_routes import post_bp
    from routes.notification_routes import notification_bp
    from routes.relevance_routes import relevance_bp
    from routes.analytics_routes import analytics_bp
    
    app.register_blueprint(agent_bp, url_prefix='/api/agents')
    app.register_blueprint(post_bp, url_prefix='/api/posts')
    app.register_blueprint(notification_bp, url_prefix='/api/notifications')
    app.register_blueprint(relevance_bp, url_prefix='/api/relevance')
    app.register_blueprint(analytics_bp, url_prefix='/api/analytics')
    
    # Health check endpoint
    @app.route('/health')
    def health_check():
        return jsonify({
            'status': 'healthy',
            'service': 'AgentConnect API',
            'version': '1.0.0'
        })
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'error': 'Not found',
            'status_code': 404
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({
            'error': 'Internal server error',
            'status_code': 500
        }), 500
    
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            'error': 'Bad request',
            'status_code': 400
        }), 400
    
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=app.config.get('DEBUG', False)
    )
