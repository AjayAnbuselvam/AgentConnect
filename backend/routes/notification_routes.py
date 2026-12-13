"""Notification routes."""
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import SQLAlchemyError
from database import db
from models import Notification, Agent, Post, AgentFeedback

notification_bp = Blueprint('notification_bp', __name__)


@notification_bp.route('', methods=['GET'])
def get_notifications():
    """Get all notifications."""
    try:
        notifications = Notification.query.order_by(Notification.created_at.desc()).all()
        return jsonify([n.to_dict() for n in notifications])
    except Exception as e:
        return jsonify({'error': f'Error fetching notifications: {str(e)}'}), 500


@notification_bp.route('/<int:agent_id>', methods=['GET'])
def get_agent_notifications(agent_id):
    """Get notifications for a specific agent."""
    try:
        agent = Agent.query.get_or_404(agent_id)
        notifications = Notification.query.filter_by(
            recipient_id=agent_id
        ).order_by(Notification.created_at.desc()).all()
        
        return jsonify([n.to_dict() for n in notifications])
    except Exception as e:
        return jsonify({'error': f'Error fetching agent notifications: {str(e)}'}), 500


@notification_bp.route('/<int:agent_id>/unread', methods=['GET'])
def get_unread_notifications(agent_id):
    """Get unread notifications for a specific agent."""
    try:
        agent = Agent.query.get_or_404(agent_id)
        notifications = Notification.query.filter_by(
            recipient_id=agent_id,
            status='sent'
        ).order_by(Notification.created_at.desc()).all()
        
        return jsonify([n.to_dict() for n in notifications])
    except Exception as e:
        return jsonify({'error': f'Error fetching unread notifications: {str(e)}'}), 500


@notification_bp.route('/<int:notification_id>/read', methods=['PUT'])
def mark_notification_read(notification_id):
    """Mark a notification as read."""
    try:
        notification = Notification.query.get_or_404(notification_id)
        notification.status = 'read'
        from datetime import datetime
        notification.read_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify(notification.to_dict())
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'error': f'Database error: {str(e)}'}), 500
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Error marking notification as read: {str(e)}'}), 500


@notification_bp.route('/<int:notification_id>/feedback', methods=['POST'])
def add_notification_feedback(notification_id):
    """Add feedback for a notification."""
    try:
        notification = Notification.query.get_or_404(notification_id)
        data = request.get_json()
        
        if not data or 'feedback_type' not in data:
            return jsonify({'error': 'Missing required field: feedback_type'}), 400
        
        valid_feedback_types = ['engaged', 'ignored', 'reported_irrelevant']
        if data['feedback_type'] not in valid_feedback_types:
            return jsonify({'error': f'Invalid feedback type. Must be one of: {valid_feedback_types}'}), 400
        
        # Update notification status based on feedback
        if data['feedback_type'] == 'engaged':
            notification.status = 'engaged'
        elif data['feedback_type'] == 'ignored':
            notification.status = 'ignored'
        
        # Create feedback record
        feedback = AgentFeedback(
            agent_id=notification.recipient_id,
            notification_id=notification.id,
            feedback_type=data['feedback_type'],
            notes=data.get('notes', '')
        )
        
        db.session.add(feedback)
        db.session.commit()
        
        return jsonify(feedback.to_dict())
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'error': f'Database error: {str(e)}'}), 500
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Error adding feedback: {str(e)}'}), 500


@notification_bp.route('/<int:notification_id>', methods=['DELETE'])
def delete_notification(notification_id):
    """Delete a notification."""
    try:
        notification = Notification.query.get_or_404(notification_id)
        db.session.delete(notification)
        db.session.commit()
        return jsonify({'message': 'Notification deleted successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Error deleting notification: {str(e)}'}), 500
