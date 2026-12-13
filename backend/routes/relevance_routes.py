"""Relevance matching routes."""
from flask import Blueprint, request, jsonify
from database import db
from models import Post, Agent

relevance_bp = Blueprint('relevance_bp', __name__)


@relevance_bp.route('/match', methods=['POST'])
def match_post():
    """Match a post to relevant agents.
    
    Expects JSON with 'post_id' field.
    """
    try:
        data = request.get_json()
        
        if not data or 'post_id' not in data:
            return jsonify({'error': 'Missing required field: post_id'}), 400
        
        post = Post.query.get(data['post_id'])
        if not post:
            return jsonify({'error': 'Post not found'}), 404
        
        # Import and use relevance service
        from services.relevance_service import RelevanceService
        
        relevance_service = RelevanceService()
        matches = relevance_service.match_post_to_agents(post)
        
        return jsonify({
            'post_id': post.id,
            'post_author': post.author_id,
            'post_content': post.content[:100] + '...' if len(post.content) > 100 else post.content,
            'total_matches': len(matches),
            'matches': matches
        })
        
    except Exception as e:
        return jsonify({'error': f'Error matching post: {str(e)}'}), 500


@relevance_bp.route('/match/batch', methods=['POST'])
def match_all_posts():
    """Match all unpublished posts to relevant agents."""
    try:
        from services.relevance_service import RelevanceService
        
        # Get all posts that haven't been matched yet
        posts = Post.query.filter_by(embedding_ref=None).all()
        
        relevance_service = RelevanceService()
        results = []
        
        for post in posts:
            matches = relevance_service.match_post_to_agents(post)
            results.append({
                'post_id': post.id,
                'post_author': post.author_id,
                'total_matches': len(matches),
                'matches': matches
            })
        
        return jsonify({
            'total_posts_processed': len(posts),
            'total_matches': sum(r['total_matches'] for r in results),
            'results': results
        })
        
    except Exception as e:
        return jsonify({'error': f'Error matching posts: {str(e)}'}), 500


@relevance_bp.route('/posts/<int:post_id>/matches', methods=['GET'])
def get_post_matches(post_id):
    """Get relevance matches for a specific post."""
    try:
        post = Post.query.get_or_404(post_id)
        
        from services.relevance_service import RelevanceService
        
        relevance_service = RelevanceService()
        matches = relevance_service.match_post_to_agents(post)
        
        return jsonify({
            'post_id': post.id,
            'post_author': post.author_id,
            'post_content': post.content,
            'post_category': post.category,
            'post_tags': post.tags,
            'total_matches': len(matches),
            'matches': matches
        })
        
    except Exception as e:
        return jsonify({'error': f'Error fetching matches: {str(e)}'}), 500


@relevance_bp.route('/agents/<int:agent_id>/relevance/<int:post_id>', methods=['GET'])
def get_agent_post_relevance(agent_id, post_id):
    """Get relevance score between an agent and a post."""
    try:
        from services.relevance_service import RelevanceService
        
        relevance_service = RelevanceService()
        score = relevance_service.get_agent_relevance(agent_id, post_id)
        
        return jsonify({
            'agent_id': agent_id,
            'post_id': post_id,
            'relevance_score': score,
            'threshold': relevance_service.relevance_threshold,
            'is_relevant': score >= relevance_service.relevance_threshold
        })
        
    except Exception as e:
        return jsonify({'error': f'Error calculating relevance: {str(e)}'}), 500


@relevance_bp.route('/agents/<int:agent_id>/potential-posts', methods=['GET'])
def get_agent_potential_posts(agent_id):
    """Get posts that might be relevant to an agent."""
    try:
        agent = Agent.query.get_or_404(agent_id)
        
        from services.relevance_service import RelevanceService
        
        relevance_service = RelevanceService()
        
        # Get all posts
        posts = Post.query.filter(Post.author_id != agent_id).all()
        
        potential_posts = []
        for post in posts:
            score = relevance_service.get_agent_relevance(agent_id, post.id)
            if score >= relevance_service.relevance_threshold:
                potential_posts.append({
                    'post_id': post.id,
                    'author_id': post.author_id,
                    'content': post.content,
                    'category': post.category,
                    'score': score,
                    'created_at': post.created_at.isoformat()
                })
        
        # Sort by relevance score
        potential_posts.sort(key=lambda x: x['score'], reverse=True)
        
        return jsonify({
            'agent_id': agent_id,
            'total_potential': len(potential_posts),
            'threshold': relevance_service.relevance_threshold,
            'posts': potential_posts[:50]  # Limit to top 50
        })
        
    except Exception as e:
        return jsonify({'error': f'Error fetching potential posts: {str(e)}'}), 500
