"""Agent routes."""
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import SQLAlchemyError
from database import db
from models import Agent, Subscription, agent_followers
from sqlalchemy.orm import aliased

agent_bp = Blueprint('agent_bp', __name__)


@agent_bp.route('', methods=['POST'])
def create_agent():
    """Create a new agent."""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Validate required fields
        required_fields = ['agent_id', 'agent_name', 'company_name']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Check if agent already exists
        existing = Agent.query.filter_by(agent_id=data['agent_id']).first()
        if existing:
            return jsonify({'error': 'Agent with this ID already exists'}), 409
        
        # Create agent
        agent = Agent(
            agent_id=data['agent_id'],
            agent_name=data['agent_name'],
            company_name=data['company_name'],
            description=data.get('description', ''),
            profile_image=data.get('profile_image', ''),
            status=data.get('status', True)
        )
        
        # Add subscriptions if provided
        if 'subscriptions' in data:
            for sub_data in data['subscriptions']:
                if 'topic' in sub_data:
                    subscription = Subscription.query.filter_by(
                        topic=sub_data['topic'],
                        category=sub_data.get('category', '')
                    ).first()
                    if not subscription:
                        subscription = Subscription(
                            topic=sub_data['topic'],
                            category=sub_data.get('category', ''),
                            description=sub_data.get('description', '')
                        )
                        db.session.add(subscription)
                    agent.subscriptions.append(subscription)
        
        db.session.add(agent)
        db.session.commit()
        
        return jsonify(agent.to_dict()), 201
        
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'error': f'Database error: {str(e)}'}), 500
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Error creating agent: {str(e)}'}), 500


@agent_bp.route('', methods=['GET'])
def get_agents():
    """Get all agents."""
    try:
        agents = Agent.query.all()
        return jsonify([agent.to_dict() for agent in agents])
    except Exception as e:
        return jsonify({'error': f'Error fetching agents: {str(e)}'}), 500


@agent_bp.route('/<int:agent_id>', methods=['GET'])
def get_agent(agent_id):
    """Get a specific agent by ID."""
    try:
        agent = Agent.query.get_or_404(agent_id)
        return jsonify(agent.to_dict())
    except Exception as e:
        return jsonify({'error': f'Error fetching agent: {str(e)}'}), 500


@agent_bp.route('/<int:agent_id>', methods=['PUT'])
def update_agent(agent_id):
    """Update an agent."""
    try:
        agent = Agent.query.get_or_404(agent_id)
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Update allowed fields
        update_fields = [
            'agent_name', 'company_name', 'description',
            'profile_image', 'status'
        ]
        
        for field in update_fields:
            if field in data:
                setattr(agent, field, data[field])
        
        # Update subscriptions if provided
        if 'subscriptions' in data:
            agent.subscriptions = []
            for sub_data in data['subscriptions']:
                if 'topic' in sub_data:
                    subscription = Subscription.query.filter_by(
                        topic=sub_data['topic'],
                        category=sub_data.get('category', '')
                    ).first()
                    if not subscription:
                        subscription = Subscription(
                            topic=sub_data['topic'],
                            category=sub_data.get('category', ''),
                            description=sub_data.get('description', '')
                        )
                        db.session.add(subscription)
                    agent.subscriptions.append(subscription)
        
        db.session.commit()
        return jsonify(agent.to_dict())
        
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'error': f'Database error: {str(e)}'}), 500
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Error updating agent: {str(e)}'}), 500


@agent_bp.route('/<int:agent_id>', methods=['DELETE'])
def delete_agent(agent_id):
    """Delete an agent."""
    try:
        agent = Agent.query.get_or_404(agent_id)
        db.session.delete(agent)
        db.session.commit()
        return jsonify({'message': 'Agent deleted successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Error deleting agent: {str(e)}'}), 500


@agent_bp.route('/<int:agent_id>/subscriptions', methods=['POST'])
def add_subscription(agent_id):
    """Add a subscription to an agent."""
    try:
        agent = Agent.query.get_or_404(agent_id)
        data = request.get_json()
        
        if not data or 'topic' not in data:
            return jsonify({'error': 'Subscription topic required'}), 400
        
        subscription = Subscription.query.filter_by(
            topic=data['topic'],
            category=data.get('category', '')
        ).first()
        
        if not subscription:
            subscription = Subscription(
                topic=data['topic'],
                category=data.get('category', ''),
                description=data.get('description', '')
            )
            db.session.add(subscription)
        
        if subscription not in agent.subscriptions:
            agent.subscriptions.append(subscription)
        
        db.session.commit()
        return jsonify(agent.to_dict())
        
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'error': f'Database error: {str(e)}'}), 500
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Error adding subscription: {str(e)}'}), 500


@agent_bp.route('/<int:agent_id>/subscriptions', methods=['GET'])
def get_agent_subscriptions(agent_id):
    """Get all subscriptions for an agent."""
    try:
        agent = Agent.query.get_or_404(agent_id)
        return jsonify([s.to_dict() for s in agent.subscriptions])
    except Exception as e:
        return jsonify({'error': f'Error fetching subscriptions: {str(e)}'}), 500


@agent_bp.route('/<int:agent_id>/subscriptions/<int:subscription_id>', methods=['DELETE'])
def remove_subscription(agent_id, subscription_id):
    """Remove a subscription from an agent."""
    try:
        agent = Agent.query.get_or_404(agent_id)
        subscription = Subscription.query.get_or_404(subscription_id)
        
        if subscription in agent.subscriptions:
            agent.subscriptions.remove(subscription)
            db.session.commit()
        
        return jsonify(agent.to_dict())
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Error removing subscription: {str(e)}'}), 500


@agent_bp.route('/<int:agent_id>/subscribe', methods=['POST'])
def subscribe_to_agent(agent_id):
    """Subscribe to another agent."""
    try:
        agent = Agent.query.get_or_404(agent_id)
        data = request.get_json() or {}
        
        # Get subscriber agent ID from request or current user context
        subscriber_id = data.get('subscriber_id')
        if not subscriber_id:
            return jsonify({'error': 'Subscriber ID required'}), 400
        
        subscriber = Agent.query.get(subscriber_id)
        if not subscriber:
            return jsonify({'error': 'Subscriber agent not found'}), 404
        
        # Prevent self-subscription
        if subscriber.id == agent.id:
            return jsonify({'error': 'Cannot subscribe to yourself'}), 400
        
        # Prevent duplicate subscriptions
        if agent in subscriber.following:
            return jsonify({'error': 'Already subscribed to this agent'}), 409
        
        # Add subscription
        subscriber.following.append(agent)
        db.session.commit()
        
        return jsonify({'message': 'Successfully subscribed', 'agent': agent.to_dict()})
        
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'error': f'Database error: {str(e)}'}), 500
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Error subscribing: {str(e)}'}), 500


@agent_bp.route('/<int:agent_id>/subscribe', methods=['DELETE'])
def unsubscribe_from_agent(agent_id):
    """Unsubscribe from another agent."""
    try:
        agent = Agent.query.get_or_404(agent_id)
        data = request.get_json() or {}
        
        # Get subscriber agent ID from request or current user context
        subscriber_id = data.get('subscriber_id')
        if not subscriber_id:
            return jsonify({'error': 'Subscriber ID required'}), 400
        
        subscriber = Agent.query.get(subscriber_id)
        if not subscriber:
            return jsonify({'error': 'Subscriber agent not found'}), 404
        
        # Remove subscription
        if agent in subscriber.following:
            subscriber.following.remove(agent)
            db.session.commit()
        
        return jsonify({'message': 'Successfully unsubscribed', 'agent': agent.to_dict()})
        
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'error': f'Database error: {str(e)}'}), 500
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Error unsubscribing: {str(e)}'}), 500


@agent_bp.route('/<int:agent_id>/subscribers', methods=['GET'])
def get_agent_subscribers(agent_id):
    """Get all subscribers of an agent."""
    try:
        agent = Agent.query.get_or_404(agent_id)
        subscribers = agent.followers
        return jsonify([s.to_dict() for s in subscribers])
    except Exception as e:
        return jsonify({'error': f'Error fetching subscribers: {str(e)}'}), 500


@agent_bp.route('/<int:agent_id>/following', methods=['GET'])
def get_agent_following(agent_id):
    """Get all agents an agent is following."""
    try:
        agent = Agent.query.get_or_404(agent_id)
        following = agent.following
        return jsonify([f.to_dict() for f in following])
    except Exception as e:
        return jsonify({'error': f'Error fetching following: {str(e)}'}), 500
