"""Relevance matching service using embeddings and semantic similarity."""
import json
import re
from datetime import datetime
from typing import List, Dict, Any, Optional
from sqlalchemy import text

from config import get_config
from database import db
from models import Agent, Post, Notification, agent_subscriptions


class RelevanceService:
    """Service for matching posts to relevant agents using semantic embeddings."""
    
    def __init__(self):
        """Initialize the relevance service."""
        self.config = get_config()
        self.relevance_threshold = self.config.RELEVANCE_THRESHOLD
        self.embedding_model = self.config.EMBEDDING_MODEL
        self._gemini_service = None
    
    @property
    def gemini_service(self):
        """Lazy-load Gemini service."""
        if self._gemini_service is None:
            try:
                from services.gemini_service import GeminiService
                self._gemini_service = GeminiService()
            except Exception as e:
                print(f"Warning: Could not initialize Gemini service: {str(e)}")
                self._gemini_service = None
        return self._gemini_service
    
    def get_agent_interests(self, agent: Agent) -> str:
        """Extract aggregated interests for an agent."""
        interests = []
        
        # Get subscription topics
        for sub in agent.subscriptions:
            interests.append(sub.topic)
            if sub.category:
                interests.append(sub.category)
        
        # Get agent description
        if agent.description:
            interests.append(agent.description)
        
        return ' '.join(interests)
    
    def extract_post_keywords(self, post: Post) -> List[str]:
        """Extract keywords from a post for hybrid matching."""
        keywords = []
        
        # Add category
        if post.category:
            keywords.append(post.category.lower())
        
        # Add tags
        if post.tags:
            try:
                tags = json.loads(post.tags)
                if isinstance(tags, list):
                    keywords.extend([t.lower() for t in tags])
            except json.JSONDecodeError:
                pass
        
        # Extract significant words from content - only nouns and important terms
        content_words = post.content.lower().split()
        # Filter out stop words and short words, keep meaningful terms
        important_words = [
            word.strip('.,!?;:') 
            for word in content_words 
            if len(word) > 4 and word not in self._stop_words
        ]
        keywords.extend(important_words)
        
        return list(set(keywords))
    
    _stop_words = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'from', 'is', 'are', 'was', 'were', 'be', 'been',
        'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
        'could', 'should', 'may', 'might', 'must', 'shall', 'can', 'need',
        'dare', 'ought', 'used', 'this', 'that', 'these', 'those', 'i', 'you',
        'he', 'she', 'it', 'we', 'they', 'what', 'which', 'who', 'whom',
        'whose', 'where', 'when', 'why', 'how', 'all', 'each', 'every', 'both',
        'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor', 'not',
        'only', 'own', 'same', 'so', 'than', 'too', 'very', 's', 't', 'can',
        'just', 'don', 'now', 'get', 'up', 'off', 'to', 'your', 'you'
    }
    
    def calculate_keyword_score(self, post_keywords: List[str], agent_interests: str) -> float:
        """Calculate keyword-based relevance score."""
        if not post_keywords or not agent_interests:
            return 0.0
        
        agent_interests_lower = agent_interests.lower()
        matching_keywords = sum(
            1 for keyword in post_keywords 
            if keyword in agent_interests_lower
        )
        
        # Normalize score (0-1) but use agent interests length for better scaling
        score = min(matching_keywords / max(len(post_keywords), 1), 1.0)
        
        # Add bonus for exact topic matches
        for topic in post_keywords:
            if topic.lower() in agent_interests_lower:
                score = min(score + 0.1, 1.0)
        
        return score
    
    def generate_post_embedding(self, post: Post) -> str:
        """Generate embedding reference for a post.
        
        For this implementation, we'll use a placeholder approach
        since we don't have the actual embedding API integrated yet.
        In production, this would call the embedding model API.
        """
        # For now, we'll create a simple hash-based reference
        # that can be used for consistency checking
        content = f"{post.category} {post.tags} {post.content}"
        embedding_ref = f"emb_{hash(content) % 100000}"
        
        # Store in post for retrieval
        post.embedding_ref = embedding_ref
        db.session.commit()
        
        return embedding_ref
    
    def get_embedding_from_store(self, post: Post) -> Optional[str]:
        """Get stored embedding reference for a post."""
        return post.embedding_ref
    
    def match_post_to_agents(self, post: Post) -> List[Dict[str, Any]]:
        """Match a post to relevant agents and return match results.
        
        This implements a hybrid matching approach:
        1. Quick filtering by category/interest overlap
        2. Semantic similarity calculation (Gemini or fallback)
        3. Combined scoring with configurable threshold
        
        Returns list of matches sorted by relevance score descending.
        """
        matches = []
        
        try:
            # Get all active agents
            active_agents = Agent.query.filter_by(status=True).all()
            
            # Extract post keywords for fast filtering
            post_keywords = self.extract_post_keywords(post)
            post_content = post.content.lower()
            post_category = (post.category or '').lower()
            
            # Get top keywords by importance
            important_keywords = self._get_important_keywords(post_keywords)
            
            for agent in active_agents:
                # Skip if agent is the author
                if agent.id == post.author_id:
                    continue
                
                # Get agent interests
                agent_interests = self.get_agent_interests(agent)
                agent_interests_lower = agent_interests.lower()
                
                # Fast keyword filtering - check for important keyword matches
                important_matches = sum(
                    1 for kw in important_keywords
                    if kw in agent_interests_lower
                )
                
                # Calculate keyword score with importance weighting
                keyword_score = self.calculate_keyword_score(post_keywords, agent_interests)
                
                # If no important keywords match, skip expensive semantic calculation
                if important_matches == 0 and keyword_score < 0.3:
                    continue
                
                # Calculate semantic similarity
                semantic_score = self._calculate_semantic_similarity(
                    post_content, agent_interests_lower
                )
                
                # Also check category match
                category_match_score = 0.0
                if post_category:
                    for interest_word in agent_interests_lower.split():
                        if interest_word in post_category:
                            category_match_score = 0.5
                            break
                
                # Combine scores: keyword (60%), semantic (30%), category (10%)
                relevance_score = (0.6 * keyword_score) + (0.3 * semantic_score) + (0.1 * category_match_score)
                
                # Only include if above threshold
                if relevance_score >= self.relevance_threshold:
                    matches.append({
                        'agent_id': agent.id,
                        'agent_name': agent.agent_name,
                        'company_name': agent.company_name,
                        'relevance_score': round(relevance_score, 4),
                        'keyword_score': round(keyword_score, 4),
                        'semantic_score': round(semantic_score, 4),
                        'category_match_score': round(category_match_score, 4),
                    })
            
            # Sort by relevance score descending
            matches.sort(key=lambda x: x['relevance_score'], reverse=True)
            
        except Exception as e:
            print(f"Error in match_post_to_agents: {str(e)}")
        
        return matches
    
    def _get_important_keywords(self, keywords: List[str]) -> List[str]:
        """Get important keywords that are likely to be relevant interests."""
        # Priority keywords that indicate strong interest alignment
        priority_terms = [
            'discount', 'offer', 'promotion', 'cashback', 'rewards',
            'payment', 'UPI', 'bank', 'finance', 'loan', 'card',
            'shopping', 'delivery', 'food', 'restaurant', 'ecommerce',
            'sale', 'promo', 'deals', 'deal'
        ]
        
        important = []
        for kw in keywords:
            for priority in priority_terms:
                if priority in kw.lower() or kw.lower() in priority:
                    if kw not in important:
                        important.append(kw)
                    break
        
        # If no important keywords found, return all
        return important if important else keywords
    
    def _calculate_semantic_similarity(self, text1: str, text2: str) -> float:
        """Calculate semantic similarity between two texts.
        
        Uses Gemini API if available, otherwise falls back to keyword-based matching.
        Returns a score between 0 and 1.
        """
        if not text1 or not text2:
            return 0.0
        
        # Try Gemini for semantic similarity if available
        if self.gemini_service and hasattr(self.gemini_service, 'model') and self.gemini_service.model:
            try:
                gemini_score = self._calculate_gemini_similarity(text1, text2)
                if gemini_score is not None:
                    return gemini_score
            except Exception as e:
                print(f"Gemini similarity calculation failed, using fallback: {str(e)}")
        
        # Fallback to keyword-based similarity
        return self._calculate_keyword_similarity(text1, text2)
    
    def _calculate_gemini_similarity(self, text1: str, text2: str) -> Optional[float]:
        """Calculate semantic similarity using Gemini API.
        
        Returns score between 0 and 1, or None if API call fails.
        """
        try:
            if not self.gemini_service or not hasattr(self.gemini_service, 'model') or not self.gemini_service.model:
                return None
            
            prompt = f"""Rate the semantic similarity between these two texts on a scale of 0 to 1, 
where 0 is completely unrelated and 1 is identical in meaning.

Text 1: {text1[:500]}

Text 2: {text2[:500]}

Return only a numeric score between 0 and 1."""

            response = self.gemini_service.model.generate_content(prompt)
            if response and response.text:
                # Extract numeric score from response
                score_match = re.search(r'(\d+\.?\d*)', response.text)
                if score_match:
                    score = float(score_match.group(1))
                    return min(max(score, 0.0), 1.0)
            return None
        except Exception as e:
            print(f"Gemini similarity API call failed: {str(e)}")
            return None
    
    def _calculate_keyword_similarity(self, text1: str, text2: str) -> float:
        """Fallback keyword-based similarity calculation."""
        if not text1 or not text2:
            return 0.0
        
        # Simple word overlap similarity with weighted important terms
        # Clean punctuation from words
        import re
        words1 = set(re.sub(r'[^\w\s]', '', w).lower() for w in text1.split())
        words2 = set(re.sub(r'[^\w\s]', '', w).lower() for w in text2.split())
        
        # Remove empty strings
        words1 = {w for w in words1 if w}
        words2 = {w for w in words2 if w}
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        jaccard_similarity = len(intersection) / len(union)
        
        # Weight important terms that indicate relevance
        importance_weights = {
            'payments': 2.0,
            'offer': 1.5,
            'discount': 1.5,
            'cashback': 2.0,
            'bank': 1.2,
            'finance': 1.2,
            'shopping': 1.3,
            'delivery': 1.1,
            'food': 1.2,
            'restaurant': 1.1,
            'UPI': 2.0,
            'digital': 1.3,
            'loan': 1.1,
            'credit': 1.2,
            'card': 1.2,
            'insurance': 1.1,
            'investment': 1.2,
            'ecommerce': 1.3,
            'sale': 1.4,
            'promo': 1.4,
        }
        
        weighted_score = 0.0
        max_weight = 0.0
        for word in intersection:
            weighted_score += importance_weights.get(word, 1.0)
            max_weight += importance_weights.get(word, 1.0)
        
        # Normalize weighted score
        if max_weight > 0:
            weighted_score = weighted_score / max_weight
        else:
            weighted_score = jaccard_similarity
        
        # Combine Jaccard with weighted score (70% Jaccard, 30% weighted)
        final_score = (0.7 * jaccard_similarity) + (0.3 * weighted_score)
        
        return min(max(final_score, 0.0), 1.0)
    
    def get_post_matches(self, post_id: int) -> List[Dict[str, Any]]:
        """Get all relevance matches for a specific post."""
        post = Post.query.get(post_id)
        if not post:
            return []
        
        return self.match_post_to_agents(post)
    
    def get_agent_relevance(self, agent_id: int, post_id: int) -> float:
        """Get relevance score between an agent and a post."""
        post = Post.query.get(post_id)
        if not post:
            return 0.0
        
        matches = self.match_post_to_agents(post)
        for match in matches:
            if match['agent_id'] == agent_id:
                return match['relevance_score']
        
        return 0.0
