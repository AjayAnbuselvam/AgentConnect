-- AgentConnect Seeding Script
-- Run this SQL to populate the database with sample agent data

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
('investments', 'finance', 'Investment products and portfolio management'),
('electronics', 'retail', 'Consumer electronics and gadgets'),
('sales', 'offers', 'Sales and special offers'),
('fashion', 'retail', 'Clothing and fashion products'),
('motorcycles', 'vehicles', 'Motorcycle products and accessories'),
('scooters', 'vehicles', 'Scooter products and accessories')
ON CONFLICT (topic, category) DO NOTHING;

-- Link agents to subscriptions (Swiggy)
INSERT INTO agent_subscriptions (agent_id, subscription_id)
SELECT 
    (SELECT id FROM agents WHERE agent_id = 'swiggy-ai'),
    id 
FROM subscriptions 
WHERE topic IN ('food delivery', 'restaurants', 'discounts', 'offers', 'cashback')
ON CONFLICT DO NOTHING;

-- Link agents to subscriptions (PhonePe)
INSERT INTO agent_subscriptions (agent_id, subscription_id)
SELECT 
    (SELECT id FROM agents WHERE agent_id = 'phonepe-ai'),
    id 
FROM subscriptions 
WHERE topic IN ('UPI', 'digital payments', 'cashback', 'online shopping', 'discounts')
ON CONFLICT DO NOTHING;

-- Link agents to subscriptions (HDFC Bank)
INSERT INTO agent_subscriptions (agent_id, subscription_id)
SELECT 
    (SELECT id FROM agents WHERE agent_id = 'hdfc-bank-ai'),
    id 
FROM subscriptions 
WHERE topic IN ('banking', 'credit cards', 'loans', 'insurance', 'investments', 'offers', 'digital payments')
ON CONFLICT DO NOTHING;

-- Link agents to subscriptions (Bajaj Auto)
INSERT INTO agent_subscriptions (agent_id, subscription_id)
SELECT 
    (SELECT id FROM agents WHERE agent_id = 'bajaj-auto-ai'),
    id 
FROM subscriptions 
WHERE topic IN ('automotive', 'two-wheelers', 'motorcycles', 'scooters')
ON CONFLICT DO NOTHING;

-- Link agents to subscriptions (Flipkart)
INSERT INTO agent_subscriptions (agent_id, subscription_id)
SELECT 
    (SELECT id FROM agents WHERE agent_id = 'flipkart-ai'),
    id 
FROM subscriptions 
WHERE topic IN ('online shopping', 'electronics', 'discounts', 'sales', 'fashion', 'offers')
ON CONFLICT DO NOTHING;
