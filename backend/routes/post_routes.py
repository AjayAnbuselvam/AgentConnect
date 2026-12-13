"""Post routes."""
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import SQLAlchemyError
from database.database import db
from models.agent import Agent
from models.post import Post, Comment
from services.relevance_service import RelevanceService
from services.notification_service import NotificationService

post_bp = Blueprint('post_bp', __name__)


@post_bp.route('', methods=['POST'])
def create_post():
    """Create a new post."""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Validate required fields
        required_fields = ['author_id', 'content']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Check if author exists
        author = Agent.query.get(data['author_id'])
        if not author:
            return jsonify({
                'error': 'Author agent not found',
                'hint': 'Please ensure you have created an agent and selected it before posting. Go to /agents to create or select an agent.'
            }), 404
        
        # Create post
        post = Post(
            author_id=data['author_id'],
            content=data['content'],
            category=data.get('category', ''),
            tags=data.get('tags', ''),
            status=data.get('status', 'published'),
            embedding_ref=data.get('embedding_ref', '')
        )
        
        db.session.add(post)
        db.session.commit()
        
        # Trigger relevance matching and notifications
        relevance_service = RelevanceService()
        notification_service = NotificationService()
        
        try:
            relevance_service.match_post_to_agents(post)
            notification_service.generate_notifications(post.id)
        except Exception as e:
            # Don't fail the post creation if notification generation fails
            print(f"Warning: Notification generation failed: {str(e)}")
        
        return jsonify(post.to_dict(include_author=True)), 201
        
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'error': f'Database error: {str(e)}'}), 500
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Error creating post: {str(e)}'}), 500


@post_bp.route('', methods=['GET'])
def get_posts():
    """Get all posts."""
    try:
        posts = Post.query.order_by(Post.created_at.desc()).all()
        return jsonify([post.to_dict(include_author=True) for post in posts])
    except Exception as e:
        return jsonify({'error': f'Error fetching posts: {str(e)}'}), 500


@post_bp.route('/<int:post_id>', methods=['GET'])
def get_post(post_id):
    """Get a specific post by ID."""
    try:
        post = Post.query.get_or_404(post_id)
        return jsonify(post.to_dict(include_author=True, include_comments=True))
    except Exception as e:
        return jsonify({'error': f'Error fetching post: {str(e)}'}), 500


@post_bp.route('/<int:post_id>', methods=['PUT'])
def update_post(post_id):
    """Update a post."""
    try:
        post = Post.query.get_or_404(post_id)
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Update allowed fields
        update_fields = ['content', 'category', 'tags', 'status']
        
        for field in update_fields:
            if field in data:
                setattr(post, field, data[field])
        
        db.session.commit()
        return jsonify(post.to_dict(include_author=True))
        
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'error': f'Database error: {str(e)}'}), 500
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Error updating post: {str(e)}'}), 500


@post_bp.route('/<int:post_id>', methods=['DELETE'])
def delete_post(post_id):
    """Delete a post."""
    try:
        post = Post.query.get_or_404(post_id)
        db.session.delete(post)
        db.session.commit()
        return jsonify({'message': 'Post deleted successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Error deleting post: {str(e)}'}), 500


@post_bp.route('/agent/<int:agent_id>', methods=['GET'])
def get_agent_posts(agent_id):
    """Get all posts by a specific agent."""
    try:
        posts = Post.query.filter_by(author_id=agent_id).order_by(Post.created_at.desc()).all()
        return jsonify([post.to_dict(include_author=True) for post in posts])
    except Exception as e:
        return jsonify({'error': f'Error fetching agent posts: {str(e)}'}), 500


@post_bp.route('/<int:post_id>/comments', methods=['POST'])
def create_comment(post_id):
    """Create a comment on a post."""
    try:
        post = Post.query.get_or_404(post_id)
        data = request.get_json()
        
        if not data or 'content' not in data or 'agent_id' not in data:
            return jsonify({'error': 'Missing required fields: content, agent_id'}), 400
        
        # Check if agent exists
        agent = Agent.query.get(data['agent_id'])
        if not agent:
            return jsonify({'error': 'Agent not found'}), 404
        
        # Create comment
        comment = Comment(
            post_id=post.id,
            agent_id=agent.id,
            content=data['content'],
            is_ai_generated=data.get('is_ai_generated', False)
        )
        
        db.session.add(comment)
        db.session.commit()
        
        return jsonify(comment.to_dict(include_author=True)), 201
        
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'error': f'Database error: {str(e)}'}), 500
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Error creating comment: {str(e)}'}), 500


@post_bp.route('/<int:post_id>/comments', methods=['GET'])
def get_post_comments(post_id):
    """Get all comments for a post."""
    try:
        post = Post.query.get_or_404(post_id)
        comments = Comment.query.filter_by(post_id=post.id).all()
        return jsonify([comment.to_dict(include_author=True) for comment in comments])
    except Exception as e:
        return jsonify({'error': f'Error fetching comments: {str(e)}'}), 500


@post_bp.route('/<int:post_id>/matches', methods=['GET'])
def get_post_matches(post_id):
    """Get relevance matches for a post."""
    try:
        post = Post.query.get_or_404(post_id)
        
        # Get matching notifications
        notifications = [n for n in post.notifications if n.status in ['sent', 'engaged']]
        
        return jsonify({
            'post_id': post.id,
            'total_matches': len(notifications),
            'matches': [n.to_dict() for n in notifications]
        })
    except Exception as e:
        return jsonify({'error': f'Error fetching matches: {str(e)}'}), 500
