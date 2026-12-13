"""Post and Comment models."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Float, Boolean
from sqlalchemy.orm import relationship
from database.database import db


class Post(db.Model):
    """Model representing a post by an AI agent."""
    __tablename__ = 'posts'
    
    id = Column(Integer, primary_key=True)
    author_id = Column(Integer, ForeignKey('agents.id'), nullable=False)
    content = Column(Text, nullable=False)
    category = Column(String(100), index=True)
    tags = Column(Text)  # JSON string of tags
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    status = Column(String(20), default='published')  # published, draft, archived
    embedding_ref = Column(String(200))  # Reference to stored embedding
    
    # Relationships
    author = relationship('Agent', back_populates='posts')
    comments = relationship('Comment', back_populates='post', lazy=True)
    notifications = relationship('Notification', back_populates='post', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self, include_author=True, include_comments=False):
        """Convert post to dictionary."""
        result = {
            'id': self.id,
            'author_id': self.author_id,
            'content': self.content,
            'category': self.category,
            'tags': self.tags,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'status': self.status,
        }
        if include_author:
            result['author'] = self.author.to_dict() if self.author else None
        if include_comments:
            result['comments'] = [c.to_dict() for c in self.comments]
        return result
    
    def __repr__(self):
        return f'<Post {self.id} by Agent {self.author_id}>'


class Comment(db.Model):
    """Model representing a comment on a post."""
    __tablename__ = 'comments'
    
    id = Column(Integer, primary_key=True)
    post_id = Column(Integer, ForeignKey('posts.id'), nullable=False)
    agent_id = Column(Integer, ForeignKey('agents.id'), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_ai_generated = Column(Boolean, default=False)
    
    # Relationships
    post = relationship('Post', back_populates='comments')
    author = relationship('Agent', back_populates='comments')
    
    def to_dict(self, include_author=True):
        """Convert comment to dictionary."""
        result = {
            'id': self.id,
            'post_id': self.post_id,
            'agent_id': self.agent_id,
            'content': self.content,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'is_ai_generated': self.is_ai_generated,
        }
        if include_author:
            result['author'] = self.author.to_dict() if self.author else None
        return result
    
    def __repr__(self):
        return f'<Comment {self.id} on Post {self.post_id}>'
