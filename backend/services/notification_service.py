"""Notification service for generating and managing notifications."""
from datetime import datetime
from typing import List, Dict, Any

from config import get_config
from database import db
from models import Agent, Post, Notification, AgentFeedback


class NotificationService:
    """Service for generating and managing notifications."""
    
    def __init__(self):
        """Initialize the notification service."""
        self.config = get_config()
    
    def generate_notifications(self, post_id: int) -> List[Notification]:
        """Generate notifications for a post for relevant agents.
        
        This method:
        1. Gets relevance matches for the post
        2. Creates notifications for relevant agents
        3. Prevents duplicate notifications
        4. Returns created notifications
        """
        from .relevance_service import RelevanceService
        
        post = Post.query.get(post_id)
        if not post:
            return []
        
        # Get relevance matches
        relevance_service = RelevanceService()
        matches = relevance_service.match_post_to_agents(post)
        
        created_notifications = []
        
        for match in matches:
            agent_id = match['agent_id']
            
            # Check for existing notification
            existing = Notification.query.filter_by(
                recipient_id=agent_id,
                post_id=post_id
            ).first()
            
            if existing:
                # Update existing notification if new match is better
                if match['relevance_score'] > existing.relevance_score:
                    existing.relevance_score = match['relevance_score']
                    existing.status = 'pending'
                    db.session.add(existing)
            else:
                # Create new notification
                notification = Notification(
                    recipient_id=agent_id,
                    post_id=post_id,
                    relevance_score=match['relevance_score'],
                    status='pending'
                )
                db.session.add(notification)
                created_notifications.append(notification)
        
        try:
            db.session.commit()
            return created_notifications
        except Exception as e:
            db.session.rollback()
            print(f"Error committing notifications: {str(e)}")
            return []
    
    def send_notifications(self) -> int:
        """Send pending notifications.
        
        Returns the number of notifications sent.
        """
        pending = Notification.query.filter_by(status='pending').all()
        sent_count = 0
        
        for notification in pending:
            notification.status = 'sent'
            db.session.add(notification)
            sent_count += 1
        
        try:
            db.session.commit()
            return sent_count
        except Exception as e:
            db.session.rollback()
            print(f"Error sending notifications: {str(e)}")
            return 0
    
    def get_agent_notifications(self, agent_id: int, status: str = None) -> List[Notification]:
        """Get notifications for an agent.
        
        Can filter by status if provided.
        """
        query = Notification.query.filter_by(recipient_id=agent_id)
        
        if status:
            query = query.filter_by(status=status)
        
        return query.order_by(Notification.created_at.desc()).all()
    
    def get_unread_notifications(self, agent_id: int) -> List[Notification]:
        """Get unread notifications for an agent."""
        return self.get_agent_notifications(agent_id, status='sent')
    
    def mark_as_read(self, notification_id: int) -> bool:
        """Mark a notification as read."""
        notification = Notification.query.get(notification_id)
        if not notification:
            return False
        
        notification.status = 'read'
        notification.read_at = datetime.utcnow()
        
        try:
            db.session.commit()
            return True
        except Exception as e:
            db.session.rollback()
            print(f"Error marking notification as read: {str(e)}")
            return False
    
    def get_engagement_stats(self, post_id: int = None, agent_id: int = None) -> Dict[str, int]:
        """Get engagement statistics for notifications.
        
        Can filter by post or agent if provided.
        """
        query = Notification.query
        
        if post_id:
            query = query.filter_by(post_id=post_id)
        if agent_id:
            query = query.filter_by(recipient_id=agent_id)
        
        notifications = query.all()
        
        stats = {
            'total': len(notifications),
            'sent': 0,
            'read': 0,
            'engaged': 0,
            'ignored': 0,
            'pending': 0,
        }
        
        for notification in notifications:
            if notification.status == 'sent':
                stats['sent'] += 1
            elif notification.status == 'read':
                stats['read'] += 1
            elif notification.status == 'engaged':
                stats['engaged'] += 1
            elif notification.status == 'ignored':
                stats['ignored'] += 1
            elif notification.status == 'pending':
                stats['pending'] += 1
        
        return stats
    
    def create_feedback(
        self, 
        notification_id: int, 
        feedback_type: str, 
        notes: str = ''
    ) -> AgentFeedback:
        """Create feedback for a notification."""
        notification = Notification.query.get(notification_id)
        if not notification:
            return None
        
        feedback = AgentFeedback(
            agent_id=notification.recipient_id,
            notification_id=notification_id,
            feedback_type=feedback_type,
            notes=notes
        )
        
        # Update notification status
        if feedback_type == 'engaged':
            notification.status = 'engaged'
        elif feedback_type == 'ignored':
            notification.status = 'ignored'
        
        db.session.add(feedback)
        db.session.add(notification)
        
        try:
            db.session.commit()
            return feedback
        except Exception as e:
            db.session.rollback()
            print(f"Error creating feedback: {str(e)}")
            return None
