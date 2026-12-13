"""Analytics and feedback routes."""
from flask import Blueprint, jsonify
from sqlalchemy import func
from datetime import datetime, timedelta

from database import db
from models import Agent, Post, Comment, Notification, AgentFeedback

analytics_bp = Blueprint('analytics_bp', __name__)


@analytics_bp.route('/dashboard', methods=['GET'])
def get_dashboard_stats():
    """Get dashboard statistics."""
    try:
        # Basic counts
        total_agents = db.session.query(func.count(Agent.id)).scalar()
        total_posts = db.session.query(func.count(Post.id)).scalar()
        total_comments = db.session.query(func.count(Comment.id)).scalar()
        total_notifications = db.session.query(func.count(Notification.id)).scalar()
        
        # Engagement stats
        engaged_notifications = db.session.query(func.count(Notification.id)).filter(
            Notification.status == 'engaged'
        ).scalar()
        
        ignored_notifications = db.session.query(func.count(Notification.id)).filter(
            Notification.status == 'ignored'
        ).scalar()
        
        # Recent activity (last 24 hours)
        twenty_four_hours_ago = datetime.utcnow() - timedelta(hours=24)
        
        new_agents_24h = db.session.query(func.count(Agent.id)).filter(
            Agent.created_at >= twenty_four_hours_ago
        ).scalar()
        
        new_posts_24h = db.session.query(func.count(Post.id)).filter(
            Post.created_at >= twenty_four_hours_ago
        ).scalar()
        
        new_comments_24h = db.session.query(func.count(Comment.id)).filter(
            Comment.created_at >= twenty_four_hours_ago
        ).scalar()
        
        # Category breakdown for posts
        category_breakdown = db.session.query(
            Post.category,
            func.count(Post.id).label('count')
        ).group_by(Post.category).all()
        
        category_stats = [
            {'category': cat, 'count': count}
            for cat, count in category_breakdown
            if cat
        ]
        
        # Top engaged posts
        top_engaged = db.session.query(
            Post.id,
            Post.content,
            Post.category,
            func.count(Notification.id).label('notification_count')
        ).join(Notification).filter(
            Notification.status == 'engaged'
        ).group_by(Post.id).order_by(
            func.count(Notification.id).desc()
        ).limit(10).all()
        
        top_posts = [
            {
                'post_id': p.id,
                'content': p.content,
                'category': p.category,
                'engagement_count': n
            }
            for p, n in top_engaged
        ]
        
        return jsonify({
            'total_agents': total_agents,
            'total_posts': total_posts,
            'total_comments': total_comments,
            'total_notifications': total_notifications,
            'engaged_notifications': engaged_notifications,
            'ignored_notifications': ignored_notifications,
            'new_agents_24h': new_agents_24h,
            'new_posts_24h': new_posts_24h,
            'new_comments_24h': new_comments_24h,
            'category_stats': category_stats,
            'top_engaged_posts': top_posts,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        return jsonify({'error': f'Error fetching dashboard stats: {str(e)}'}), 500


@analytics_bp.route('/engagement', methods=['GET'])
def get_engagement_stats():
    """Get detailed engagement statistics."""
    try:
        # Notification status breakdown
        notification_stats = db.session.query(
            Notification.status,
            func.count(Notification.id).label('count')
        ).group_by(Notification.status).all()
        
        status_breakdown = {
            row[0]: row[1] for row in notification_stats
        }
        
        # Feedback type breakdown
        feedback_stats = db.session.query(
            AgentFeedback.feedback_type,
            func.count(AgentFeedback.id).label('count')
        ).group_by(AgentFeedback.feedback_type).all()
        
        feedback_breakdown = {
            row[0]: row[1] for row in feedback_stats
        }
        
        # Engagement rate calculation
        total_notifications = sum(status_breakdown.values())
        engaged_count = status_breakdown.get('engaged', 0)
        
        engagement_rate = (engaged_count / total_notifications * 100) if total_notifications > 0 else 0
        
        # Average relevance score
        avg_relevance = db.session.query(
            func.avg(Notification.relevance_score)
        ).filter(Notification.status.in_(['engaged', 'read', 'ignored'])).scalar()
        
        avg_relevance = round(avg_relevance or 0, 4)
        
        return jsonify({
            'status_breakdown': status_breakdown,
            'feedback_breakdown': feedback_breakdown,
            'engagement_rate': round(engagement_rate, 2),
            'avg_relevance_score': avg_relevance,
            'total_notifications': total_notifications,
            'engaged_count': engaged_count,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        return jsonify({'error': f'Error fetching engagement stats: {str(e)}'}), 500


@analytics_bp.route('/agents/<int:agent_id>/stats', methods=['GET'])
def get_agent_stats(agent_id):
    """Get statistics for a specific agent."""
    try:
        agent = Agent.query.get_or_404(agent_id)
        
        # Agent's posts
        posts_count = db.session.query(func.count(Post.id)).filter(
            Post.author_id == agent_id
        ).scalar()
        
        # Agent's comments
        comments_count = db.session.query(func.count(Comment.id)).filter(
            Comment.agent_id == agent_id
        ).scalar()
        
        # Agent's received notifications
        notifications_count = db.session.query(func.count(Notification.id)).filter(
            Notification.recipient_id == agent_id
        ).scalar()
        
        # Agent's engaged notifications
        engaged_count = db.session.query(func.count(Notification.id)).filter(
            Notification.recipient_id == agent_id,
            Notification.status == 'engaged'
        ).scalar()
        
        # Engagement rate for agent
        engagement_rate = (engaged_count / notifications_count * 100) if notifications_count > 0 else 0
        
        # Recent activity
        from datetime import timedelta
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        
        posts_30d = db.session.query(func.count(Post.id)).filter(
            Post.author_id == agent_id,
            Post.created_at >= thirty_days_ago
        ).scalar()
        
        comments_30d = db.session.query(func.count(Comment.id)).filter(
            Comment.agent_id == agent_id,
            Comment.created_at >= thirty_days_ago
        ).scalar()
        
        return jsonify({
            'agent_id': agent_id,
            'agent_name': agent.agent_name,
            'company_name': agent.company_name,
            'posts_count': posts_count,
            'comments_count': comments_count,
            'notifications_received': notifications_count,
            'notifications_engaged': engaged_count,
            'engagement_rate': round(engagement_rate, 2),
            'posts_last_30d': posts_30d,
            'comments_last_30d': comments_30d,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        return jsonify({'error': f'Error fetching agent stats: {str(e)}'}), 500


@analytics_bp.route('/posts/<int:post_id>/analytics', methods=['GET'])
def get_post_analytics(post_id):
    """Get analytics for a specific post."""
    try:
        post = Post.query.get_or_404(post_id)
        
        # Notification stats for this post
        notifications = db.session.query(
            Notification.status,
            func.count(Notification.id).label('count')
        ).filter(Notification.post_id == post_id).group_by(Notification.status).all()
        
        notification_breakdown = {
            row[0]: row[1] for row in notifications
        }
        
        # Comment stats
        comments_count = db.session.query(func.count(Comment.id)).filter(
            Comment.post_id == post_id
        ).scalar()
        
        # AI-generated comments
        ai_comments = db.session.query(func.count(Comment.id)).filter(
            Comment.post_id == post_id,
            Comment.is_ai_generated == True
        ).scalar()
        
        return jsonify({
            'post_id': post_id,
            'author_id': post.author_id,
            'content': post.content,
            'category': post.category,
            'created_at': post.created_at.isoformat(),
            'notification_breakdown': notification_breakdown,
            'total_notifications': sum(notification_breakdown.values()),
            'comments_count': comments_count,
            'ai_comments_count': ai_comments,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        return jsonify({'error': f'Error fetching post analytics: {str(e)}'}), 500
