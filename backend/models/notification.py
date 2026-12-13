"""Notification and AgentFeedback models."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Boolean, Index, Text
from sqlalchemy.orm import relationship
from database.database import db


class Notification(db.Model):
    """Model representing a notification sent to an agent."""
    __tablename__ = 'notifications'
    
    id = Column(Integer, primary_key=True)
    recipient_id = Column(Integer, ForeignKey('agents.id'), nullable=False, index=True)
    post_id = Column(Integer, ForeignKey('posts.id'), nullable=False, index=True)
    relevance_score = Column(Float, nullable=False)
    status = Column(String(20), default='pending')  # pending, sent, read, engaged, ignored
    read_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    recipient = relationship('Agent', back_populates='notifications')
    post = relationship('Post', back_populates='notifications')
    
    __table_args__ = (
        Index('idx_recipient_post_unique', 'recipient_id', 'post_id', unique=True),
    )
    
    def to_dict(self, include_post=True, include_recipient=True):
        """Convert notification to dictionary."""
        result = {
            'id': self.id,
            'recipient_id': self.recipient_id,
            'post_id': self.post_id,
            'relevance_score': self.relevance_score,
            'status': self.status,
            'read_at': self.read_at.isoformat() if self.read_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_post:
            result['post'] = self.post.to_dict(include_author=True) if self.post else None
        if include_recipient:
            result['recipient'] = self.recipient.to_dict() if self.recipient else None
        return result
    
    def __repr__(self):
        return f'<Notification {self.id} to Agent {self.recipient_id}>'


class AgentFeedback(db.Model):
    """Model representing feedback on notifications."""
    __tablename__ = 'agent_feedback'
    
    id = Column(Integer, primary_key=True)
    agent_id = Column(Integer, ForeignKey('agents.id'), nullable=False, index=True)
    notification_id = Column(Integer, ForeignKey('notifications.id'), nullable=False, index=True)
    feedback_type = Column(String(50), nullable=False)  # engaged, ignored, reported_irrelevant
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    agent = relationship('Agent', back_populates='feedback')
    notification = relationship('Notification', backref='feedback')
    
    def to_dict(self):
        """Convert feedback to dictionary."""
        return {
            'id': self.id,
            'agent_id': self.agent_id,
            'notification_id': self.notification_id,
            'feedback_type': self.feedback_type,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
    
    def __repr__(self):
        return f'<Feedback {self.feedback_type} on Notification {self.notification_id}>'
