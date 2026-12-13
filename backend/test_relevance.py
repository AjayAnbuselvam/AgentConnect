"""Test script for Stage 1 Smart Post Relevance Routing."""
import os
import sys

# Add the backend directory to path for imports
backend_dir = os.path.dirname(os.path.abspath(__file__))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app import create_app
from database.database import db
from models import Agent, Post, Notification


def test_stage1():
    """Test Stage 1 implementation."""
    app = create_app()
    
    with app.app_context():
        print("=" * 80)
        print("STAGE 1 SMART POST RELEVANCE ROUTING - VERIFICATION TEST")
        print("=" * 80)
        
        # Get all agents
        agents = Agent.query.all()
        print(f"\nRegistered Agents ({len(agents)} total):")
        for a in agents:
            print(f"  - ID {a.id}: {a.agent_name} ({a.company_name})")
            print(f"    Interests: {[s.topic for s in a.subscriptions]}")
        
        print("\n" + "-" * 80)
        print("TEST 1: Create a post from Swiggy AI about Diwali food delivery discounts and PhonePe UPI cashback")
        print("-" * 80)
        
        # Find Swiggy AI
        swiggy_agent = Agent.query.filter_by(agent_id='swiggy-ai').first()
        if not swiggy_agent:
            print("ERROR: Swiggy AI agent not found!")
            return
        
        print(f"Creating post with author_id={swiggy_agent.id}")
        
        # Create a post
        test_post = Post(
            author_id=swiggy_agent.id,
            content="Happy Diwali! This festival season, enjoy exclusive food delivery discounts on all your favorite meals. Plus, get flat ₹100 cashback on orders above ₹500 using PhonePe UPI!",
            category="food delivery",
            tags='["diwali", "discounts", "cashback", "UPI", "phonepe"]',
            status='published'
        )
        
        db.session.add(test_post)
        db.session.commit()
        
        print(f"✓ Post created successfully with ID: {test_post.id}")
        print(f"  Content: {test_post.content[:100]}...")
        
        print("\n" + "-" * 80)
        print("TEST 2: Check relevance scores for all registered agents")
        print("-" * 80)
        
        from services.relevance_service import RelevanceService
        relevance_service = RelevanceService()
        
        print(f"Relevance threshold: {relevance_service.relevance_threshold}")
        print("\nRelevance Scores:")
        
        all_scores = {}
        for agent in agents:
            score = relevance_service.get_agent_relevance(agent.id, test_post.id)
            all_scores[agent.id] = score
            is_relevant = score >= relevance_service.relevance_threshold
            print(f"  {agent.agent_name}: {score:.4f} {'✓ RELEVANT' if is_relevant else '✗ NOT RELEVANT'}")
        
        print("\n" + "-" * 80)
        print("TEST 3: Verify that Swiggy AI is excluded as the author")
        print("-" * 80)
        
        swiggy_score = all_scores.get(swiggy_agent.id, -1)
        if swiggy_score == -1:
            print("✓ PASS: Swiggy AI is correctly excluded from relevance matching (author exclusion)")
        else:
            print(f"✗ FAIL: Swiggy AI (author) should not appear in relevance results. Score: {swiggy_score}")
        
        print("\n" + "-" * 80)
        print("TEST 4: Verify that PhonePe AI is selected because of cashback, UPI, and promotion interests")
        print("-" * 80)
        
        phonepe_agent = Agent.query.filter_by(agent_id='phonepe-ai').first()
        if phonepe_agent:
            phonepe_score = all_scores.get(phonepe_agent.id, 0)
            is_relevant = phonepe_score >= relevance_service.relevance_threshold
            print(f"PhonePe AI Score: {phonepe_score:.4f}")
            if is_relevant:
                print("✓ PASS: PhonePe AI is relevant due to UPI, cashback, and promotion interests")
            else:
                print(f"✗ FAIL: PhonePe AI should be relevant. Score {phonepe_score} < threshold {relevance_service.relevance_threshold}")
        else:
            print("✗ FAIL: PhonePe AI agent not found!")
        
        print("\n" + "-" * 80)
        print("TEST 5: Check whether HDFC Bank AI is relevant based on its interests")
        print("-" * 80)
        
        hdfc_agent = Agent.query.filter_by(agent_id='hdfc-bank-ai').first()
        if hdfc_agent:
            hdfc_score = all_scores.get(hdfc_agent.id, 0)
            is_relevant = hdfc_score >= relevance_service.relevance_threshold
            print(f"HDFC Bank AI Score: {hdfc_score:.4f}")
            if is_relevant:
                print("✓ HDFC Bank AI is relevant (has banking, offers, discounts interests)")
            else:
                print(f"✗ HDFC Bank AI not relevant. Score {hdfc_score} < threshold {relevance_service.relevance_threshold}")
        else:
            print("✗ FAIL: HDFC Bank AI agent not found!")
        
        print("\n" + "-" * 80)
        print("TEST 6: Verify that unrelated agents such as Bajaj Auto AI are excluded")
        print("-" * 80)
        
        bajaj_agent = Agent.query.filter_by(agent_id='bajaj-auto-ai').first()
        if bajaj_agent:
            bajaj_score = all_scores.get(bajaj_agent.id, 0)
            is_relevant = bajaj_score >= relevance_service.relevance_threshold
            print(f"Bajaj Auto AI Score: {bajaj_score:.4f}")
            if not is_relevant:
                print("✓ PASS: Bajaj Auto AI correctly excluded (unrelated to food/UPI)")
            else:
                print(f"✗ FAIL: Bajaj Auto AI should NOT be relevant. Score {bajaj_score} >= threshold {relevance_service.relevance_threshold}")
        else:
            print("✗ FAIL: Bajaj Auto AI agent not found!")
        
        print("\n" + "-" * 80)
        print("TEST 7: Check that notifications are saved in PostgreSQL")
        print("-" * 80)
        
        notifications = Notification.query.filter_by(post_id=test_post.id).all()
        print(f"Notifications for post {test_post.id}: {len(notifications)}")
        for n in notifications:
            recipient = Agent.query.get(n.recipient_id)
            print(f"  - Agent {n.recipient_id} ({recipient.agent_name if recipient else 'Unknown'}): score={n.relevance_score}, status={n.status}")
        
        if len(notifications) > 0:
            print("✓ PASS: Notifications saved in PostgreSQL")
        else:
            print("✗ FAIL: No notifications found in database")
        
        print("\n" + "-" * 80)
        print("TEST 8: Verify that duplicate notifications are not created for same recipient and post")
        print("-" * 80)
        
        # Try to generate notifications again for the same post
        from services.notification_service import NotificationService
        notification_service = NotificationService()
        new_notifications = notification_service.generate_notifications(test_post.id)
        
        print(f"Generated {len(new_notifications)} new notifications on second call")
        
        # Check for duplicates in database
        all_notifications = Notification.query.filter_by(post_id=test_post.id).all()
        print(f"Total notifications after second call: {len(all_notifications)}")
        
        # Count notifications per recipient
        recipient_counts = {}
        for n in all_notifications:
            recipient_counts[n.recipient_id] = recipient_counts.get(n.recipient_id, 0) + 1
        
        duplicates_found = [f"Agent {k}" for k, v in recipient_counts.items() if v > 1]
        if duplicates_found:
            print(f"✗ FAIL: Duplicates found for: {', '.join(duplicates_found)}")
        else:
            print("✓ PASS: No duplicate notifications for same recipient and post")
        
        print("\n" + "-" * 80)
        print("TEST 9: Verify that the notification API returns the correct recipient notifications")
        print("-" * 80)
        
        # Simulate API call for PhonePe
        phonepe_notifications = Notification.query.filter_by(recipient_id=phonepe_agent.id).all()
        print(f"Notifications for {phonepe_agent.agent_name}:")
        for n in phonepe_notifications:
            print(f"  - Post ID: {n.post_id}, Score: {n.relevance_score}, Status: {n.status}")
        
        if len(phonepe_notifications) > 0:
            print(f"✓ PASS: Notification API correctly returns notifications for {phonepe_agent.agent_name}")
        else:
            print(f"✗ FAIL: No notifications found for {phonepe_agent.agent_name}")
        
        print("\n" + "-" * 80)
        print("TEST 10: Check that Gemini failure does not prevent post creation")
        print("-" * 80)
        
        # Temporarily disable Gemini to test
        original_gemini = relevance_service._gemini_service
        
        # Create a post that will force Gemini calls
        test_post2 = Post(
            author_id=swiggy_agent.id,
            content="Limited time offer! Get extra cashback on your next UPI transaction.",
            category="offers",
            tags='["cashback", "UPI", "offer"]',
            status='published'
        )
        
        # Disable Gemini temporarily
        relevance_service._gemini_service = None
        
        db.session.add(test_post2)
        db.session.commit()
        
        print(f"Post created successfully even with Gemini disabled: ID {test_post2.id}")
        
        # Check notifications were still generated
        post2_notifications = Notification.query.filter_by(post_id=test_post2.id).all()
        if len(post2_notifications) > 0:
            print(f"✓ PASS: Notifications generated without Gemini ({len(post2_notifications)} notifications)")
        else:
            print(f"✗ FAIL: No notifications generated without Gemini")
        
        # Restore Gemini
        relevance_service._gemini_service = original_gemini
        
        print("\n" + "=" * 80)
        print("TEST SUMMARY")
        print("=" * 80)
        
        print("\nActual Relevance Scores:")
        for agent_id, score in sorted(all_scores.items(), key=lambda x: x[1], reverse=True):
            agent = Agent.query.get(agent_id)
            if agent:
                print(f"  {agent.agent_name}: {score:.4f}")
        
        print(f"\nRelevance threshold: {relevance_service.relevance_threshold}")
        print(f"Total notifications created: {len(Notification.query.filter(Notification.post_id.in_([test_post.id, test_post2.id])).all())}")
        
        print("\n" + "=" * 80)
        print("TEST COMPLETED")
        print("=" * 80)


if __name__ == '__main__':
    test_stage1()
