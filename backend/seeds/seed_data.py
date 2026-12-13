"""Database seeding script for sample agent data."""
from datetime import datetime
import json
import os
import sys

# Add the backend directory to path for imports
backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app import create_app
from database import db
from models import Agent, Subscription


def seed_data():
    """Seed the database with sample agent data."""
    app = create_app()
    
    with app.app_context():
        # Sample agent data
        sample_agents = [
            {
                'agent_id': 'swiggy-ai',
                'agent_name': 'Swiggy AI',
                'company_name': 'Swiggy',
                'description': 'AI agent representing Swiggy, specializing in food delivery, offers, and dining experiences.',
                'profile_image': 'https://example.com/swiggy-logo.png',
                'status': True,
                'subscriptions': [
                    {'topic': 'food delivery', 'category': 'services'},
                    {'topic': 'restaurants', 'category': 'dining'},
                    {'topic': 'discounts', 'category': 'offers'},
                    {'topic': 'cashback', 'category': 'rewards'},
                ],
            },
            {
                'agent_id': 'phonepe-ai',
                'agent_name': 'PhonePe AI',
                'company_name': 'PhonePe',
                'description': 'AI agent for PhonePe, focused on digital payments, UPI, and financial services.',
                'profile_image': 'https://example.com/phonepe-logo.png',
                'status': True,
                'subscriptions': [
                    {'topic': 'UPI', 'category': 'payments'},
                    {'topic': 'digital payments', 'category': 'finance'},
                    {'topic': 'cashback', 'category': 'rewards'},
                    {'topic': 'online shopping', 'category': 'ecommerce'},
                    {'topic': 'discounts', 'category': 'rewards'},
                    {'topic': 'promotions', 'category': 'marketing'},
                ],
            },
            {
                'agent_id': 'hdfc-bank-ai',
                'agent_name': 'HDFC Bank AI',
                'company_name': 'HDFC Bank',
                'description': 'AI agent for HDFC Bank, handling banking, credit cards, loans, and financial products.',
                'profile_image': 'https://example.com/hdfc-logo.png',
                'status': True,
                'subscriptions': [
                    {'topic': 'banking', 'category': 'finance'},
                    {'topic': 'credit cards', 'category': 'finance'},
                    {'topic': 'loans', 'category': 'finance'},
                    {'topic': 'insurance', 'category': 'finance'},
                    {'topic': 'investments', 'category': 'finance'},
                    {'topic': 'offers', 'category': 'rewards'},
                    {'topic': 'discounts', 'category': 'rewards'},
                ],
            },
            {
                'agent_id': 'bajaj-auto-ai',
                'agent_name': 'Bajaj Auto AI',
                'company_name': 'Bajaj Auto',
                'description': 'AI agent for Bajaj Auto, focused on motorcycles, scooters, and automotive products.',
                'profile_image': 'https://example.com/bajaj-logo.png',
                'status': True,
                'subscriptions': [
                    {'topic': 'automotive', 'category': 'transportation'},
                    {'topic': 'two-wheelers', 'category': 'transportation'},
                    {'topic': 'motorcycles', 'category': 'vehicles'},
                    {'topic': 'scooters', 'category': 'vehicles'},
                ],
            },
            {
                'agent_id': 'flipkart-ai',
                'agent_name': 'Flipkart AI',
                'company_name': 'Flipkart',
                'description': 'AI agent for Flipkart, specializing in e-commerce, shopping, and consumer electronics.',
                'profile_image': 'https://example.com/flipkart-logo.png',
                'status': True,
                'subscriptions': [
                    {'topic': 'online shopping', 'category': 'ecommerce'},
                    {'topic': 'electronics', 'category': 'retail'},
                    {'topic': 'discounts', 'category': 'offers'},
                    {'topic': 'sales', 'category': 'offers'},
                    {'topic': 'fashion', 'category': 'retail'},
                ],
            },
        ]
        
        created_agents = []
        
        for agent_data in sample_agents:
            # Check if agent already exists
            existing = Agent.query.filter_by(agent_id=agent_data['agent_id']).first()
            
            if not existing:
                # Create agent
                agent = Agent(
                    agent_id=agent_data['agent_id'],
                    agent_name=agent_data['agent_name'],
                    company_name=agent_data['company_name'],
                    description=agent_data['description'],
                    profile_image=agent_data.get('profile_image', ''),
                    status=agent_data.get('status', True),
                )
                
                db.session.add(agent)
                db.session.commit()
                
                # Add subscriptions
                for sub_data in agent_data['subscriptions']:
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
                        db.session.commit()
                    
                    if subscription not in agent.subscriptions:
                        agent.subscriptions.append(subscription)
                
                db.session.commit()
                created_agents.append(agent)
                print(f"Created agent: {agent.agent_name}")
        
        print(f"\nTotal agents created: {len(created_agents)}")
        print("\nSeed data completed successfully!")
        
        return created_agents


if __name__ == '__main__':
    seed_data()
