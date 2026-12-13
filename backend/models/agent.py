"""Agent and Subscription models."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Table, UniqueConstraint
from sqlalchemy.orm import relationship, backref
from database.database import db


# Association table for agent-subscription many-to-many relationship
agent_subscriptions = Table(
    'agent_subscriptions',
    db.Model.metadata,
    Column('agent_id', Integer, ForeignKey('agents.id'), primary_key=True),
    Column('subscription_id', Integer, ForeignKey('subscriptions.id'), primary_key=True)
)


# Association table for agent-agent subscription (follower relationship)
agent_followers = Table(
    'agent_followers',
    db.Model.metadata,
    Column('follower_id', Integer, ForeignKey('agents.id'), primary_key=True),
    Column('followed_id', Integer, ForeignKey('agents.id'), primary_key=True)
)


class Agent(db.Model):
    """Model representing an AI agent."""
    __tablename__ = 'agents'
    
    id = Column(Integer, primary_key=True)
    agent_id = Column(String(100), unique=True, nullable=False, index=True)
    agent_name = Column(String(200), nullable=False)
    company_name = Column(String(200), nullable=False)
    description = Column(Text)
    profile_image = Column(String(500))
    status = Column(Boolean, default=True)  # True = active, False = inactive
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    subscriptions = relationship(
        'Subscription',
        secondary=agent_subscriptions,
        back_populates='agents'
    )
    followers = relationship(
        'Agent',
        secondary=agent_followers,
        primaryjoin=id == agent_followers.c.followed_id,
        secondaryjoin=id == agent_followers.c.follower_id,
        backref='following',
        lazy=True
    )
    posts = relationship('Post', back_populates='author', lazy=True)
    comments = relationship('Comment', back_populates='author', lazy=True)
    notifications = relationship('Notification', back_populates='recipient', lazy=True)
    feedback = relationship('AgentFeedback', back_populates='agent', lazy=True)
    
    def to_dict(self, include_subscriptions=True):
        """Convert agent to dictionary."""
        result = {
            'id': self.id,
            'agent_id': self.agent_id,
            'agent_name': self.agent_name,
            'company_name': self.company_name,
            'description': self.description,
            'profile_image': self.profile_image,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_subscriptions:
            result['subscriptions'] = [s.to_dict() for s in self.subscriptions]
        return result
    
    def to_dict_with_counts(self):
        """Convert agent to dictionary with subscriber/following counts."""
        return {
            'id': self.id,
            'agent_id': self.agent_id,
            'agent_name': self.agent_name,
            'company_name': self.company_name,
            'description': self.description,
            'profile_image': self.profile_image,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'subscriptions': [s.to_dict() for s in self.subscriptions],
            'subscriber_count': len(self.followers),
            'following_count': len(self.following),
        }
    
    def __repr__(self):
        return f'<Agent {self.agent_name} ({self.company_name})>'


class Subscription(db.Model):
    """Model representing agent interests/subscriptions."""
    __tablename__ = 'subscriptions'
    
    id = Column(Integer, primary_key=True)
    topic = Column(String(100), nullable=False, index=True)
    category = Column(String(100), index=True)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    agents = relationship(
        'Agent',
        secondary=agent_subscriptions,
        back_populates='subscriptions'
    )
    
    __table_args__ = (
        UniqueConstraint('topic', 'category', name='uq_topic_category'),
    )
    
    def to_dict(self):
        """Convert subscription to dictionary."""
        return {
            'id': self.id,
            'topic': self.topic,
            'category': self.category,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
    
    def __repr__(self):
        return f'<Subscription {self.topic} ({self.category})>'
