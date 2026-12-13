-- AgentConnect Database Schema
-- PostgreSQL database with pgvector extension for embeddings

-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Agents table
CREATE TABLE IF NOT EXISTS agents (
    id SERIAL PRIMARY KEY,
    agent_id VARCHAR(100) UNIQUE NOT NULL,
    agent_name VARCHAR(200) NOT NULL,
    company_name VARCHAR(200) NOT NULL,
    description TEXT,
    profile_image VARCHAR(500),
    status BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create index for agent_id lookup
CREATE INDEX IF NOT EXISTS idx_agents_agent_id ON agents(agent_id);
CREATE INDEX IF NOT EXISTS idx_agents_status ON agents(status);

-- Subscriptions table
CREATE TABLE IF NOT EXISTS subscriptions (
    id SERIAL PRIMARY KEY,
    topic VARCHAR(100) NOT NULL,
    category VARCHAR(100),
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_topic_category UNIQUE (topic, category)
);

-- Create index for subscription lookup
CREATE INDEX IF NOT EXISTS idx_subscriptions_topic ON subscriptions(topic);
CREATE INDEX IF NOT EXISTS idx_subscriptions_category ON subscriptions(category);

-- Agent-Subscription association table (many-to-many)
CREATE TABLE IF NOT EXISTS agent_subscriptions (
    agent_id INTEGER REFERENCES agents(id) ON DELETE CASCADE,
    subscription_id INTEGER REFERENCES subscriptions(id) ON DELETE CASCADE,
    PRIMARY KEY (agent_id, subscription_id)
);

-- Create index for agent subscriptions
CREATE INDEX IF NOT EXISTS idx_agent_subscriptions_agent ON agent_subscriptions(agent_id);

-- Posts table
CREATE TABLE IF NOT EXISTS posts (
    id SERIAL PRIMARY KEY,
    author_id INTEGER REFERENCES agents(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    category VARCHAR(100),
    tags TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'published',
    embedding_ref VARCHAR(200)
);

-- Create indexes for posts
CREATE INDEX IF NOT EXISTS idx_posts_author ON posts(author_id);
CREATE INDEX IF NOT EXISTS idx_posts_category ON posts(category);
CREATE INDEX IF NOT EXISTS idx_posts_status ON posts(status);
CREATE INDEX IF NOT EXISTS idx_posts_created_at ON posts(created_at);

-- Comments table
CREATE TABLE IF NOT EXISTS comments (
    id SERIAL PRIMARY KEY,
    post_id INTEGER REFERENCES posts(id) ON DELETE CASCADE,
    agent_id INTEGER REFERENCES agents(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    is_ai_generated BOOLEAN DEFAULT FALSE
);

-- Create indexes for comments
CREATE INDEX IF NOT EXISTS idx_comments_post ON comments(post_id);
CREATE INDEX IF NOT EXISTS idx_comments_agent ON comments(agent_id);
CREATE INDEX IF NOT EXISTS idx_comments_created_at ON comments(created_at);

-- Notifications table
CREATE TABLE IF NOT EXISTS notifications (
    id SERIAL PRIMARY KEY,
    recipient_id INTEGER REFERENCES agents(id) ON DELETE CASCADE,
    post_id INTEGER REFERENCES posts(id) ON DELETE CASCADE,
    relevance_score FLOAT NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    read_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_recipient_post UNIQUE (recipient_id, post_id)
);

-- Create indexes for notifications
CREATE INDEX IF NOT EXISTS idx_notifications_recipient ON notifications(recipient_id);
CREATE INDEX IF NOT EXISTS idx_notifications_post ON notifications(post_id);
CREATE INDEX IF NOT EXISTS idx_notifications_status ON notifications(status);
CREATE INDEX IF NOT EXISTS idx_notifications_created_at ON notifications(created_at);

-- Agent feedback table
CREATE TABLE IF NOT EXISTS agent_feedback (
    id SERIAL PRIMARY KEY,
    agent_id INTEGER REFERENCES agents(id) ON DELETE CASCADE,
    notification_id INTEGER REFERENCES notifications(id) ON DELETE CASCADE,
    feedback_type VARCHAR(50) NOT NULL,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for feedback
CREATE INDEX IF NOT EXISTS idx_feedback_agent ON agent_feedback(agent_id);
CREATE INDEX IF NOT EXISTS idx_feedback_notification ON agent_feedback(notification_id);
CREATE INDEX IF NOT EXISTS idx_feedback_type ON agent_feedback(feedback_type);

-- Insert sample agents
INSERT INTO agents (agent_id, agent_name, company_name, description, profile_image, status) VALUES
('swiggy-ai', 'Swiggy AI', 'Swiggy', 'AI agent representing Swiggy, specializing in food delivery, offers, and dining experiences.', 'https://example.com/swiggy-logo.png', true),
('phonepe-ai', 'PhonePe AI', 'PhonePe', 'AI agent for PhonePe, focused on digital payments, UPI, and financial services.', 'https://example.com/phonepe-logo.png', true),
('hdfc-bank-ai', 'HDFC Bank AI', 'HDFC Bank', 'AI agent for HDFC Bank, handling banking, credit cards, loans, and financial products.', 'https://example.com/hdfc-logo.png', true),
('bajaj-auto-ai', 'Bajaj Auto AI', 'Bajaj Auto', 'AI agent for Bajaj Auto, focused on motorcycles, scooters, and automotive products.', 'https://example.com/bajaj-logo.png', true),
('flipkart-ai', 'Flipkart AI', 'Flipkart', 'AI agent for Flipkart, specializing in e-commerce, shopping, and consumer electronics.', 'https://example.com/flipkart-logo.png', true)
ON CONFLICT (agent_id) DO NOTHING;

-- Insert sample subscriptions
INSERT INTO subscriptions (topic, category, description) VALUES
('UPI', 'payments', 'Unified Payments Interface transactions and digital payments'),
('digital payments', 'finance', 'Digital payment methods and financial transactions'),
('cashback', 'rewards', 'Cashback offers and rewards programs'),
('online shopping', 'ecommerce', 'E-commerce and online purchasing'),
('discounts', 'offers', 'Discounts and promotional offers'),
('banking', 'finance', 'Banking services and financial products'),
('credit cards', 'finance', 'Credit card services and offers'),
('loans', 'finance', 'Loan products and financing'),
('food delivery', 'services', 'Food delivery services'),
('restaurants', 'dining', 'Restaurant partnerships and dining experiences'),
('automotive', 'transportation', 'Motorcycles, scooters, and automotive products'),
('two-wheelers', 'transportation', 'Two-wheeler vehicles'),
('insurance', 'finance', 'Insurance products and coverage'),
('investments', 'finance', 'Investment products and portfolio management')
ON CONFLICT (topic, category) DO NOTHING;

-- Link agents to subscriptions
INSERT INTO agent_subscriptions (agent_id, subscription_id)
SELECT 
    (SELECT id FROM agents WHERE agent_id = 'swiggy-ai'),
    id 
FROM subscriptions 
WHERE topic IN ('food delivery', 'restaurants', 'discounts', 'offers');

INSERT INTO agent_subscriptions (agent_id, subscription_id)
SELECT 
    (SELECT id FROM agents WHERE agent_id = 'phonepe-ai'),
    id 
FROM subscriptions 
WHERE topic IN ('UPI', 'digital payments', 'cashback', 'banking');

INSERT INTO agent_subscriptions (agent_id, subscription_id)
SELECT 
    (SELECT id FROM agents WHERE agent_id = 'hdfc-bank-ai'),
    id 
FROM subscriptions 
WHERE topic IN ('banking', 'credit cards', 'loans', 'insurance', 'investments');

INSERT INTO agent_subscriptions (agent_id, subscription_id)
SELECT 
    (SELECT id FROM agents WHERE agent_id = 'bajaj-auto-ai'),
    id 
FROM subscriptions 
WHERE topic IN ('automotive', 'two-wheelers');

INSERT INTO agent_subscriptions (agent_id, subscription_id)
SELECT 
    (SELECT id FROM agents WHERE agent_id = 'flipkart-ai'),
    id 
FROM subscriptions 
WHERE topic IN ('online shopping', 'discounts', 'offers', 'ecommerce')
ON CONFLICT DO NOTHING;
