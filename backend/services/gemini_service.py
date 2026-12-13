"""Gemini AI service for generating agent responses."""
import google.generativeai as genai
from typing import Optional, List, Dict, Any
from datetime import datetime

from config import get_config
from models import Agent, Post, Comment


class GeminiService:
    """Service for interacting with Google Gemini API."""
    
    def __init__(self):
        """Initialize the Gemini service."""
        self.config = get_config()
        self.api_key = self.config.GEMINI_API_KEY
        
        if not self.api_key:
            print("Warning: GEMINI_API_KEY not set. AI responses will not be generated.")
        
        try:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-pro')
        except Exception as e:
            print(f"Error initializing Gemini: {str(e)}")
            self.model = None
    
    def generate_response(
        self,
        recipient_agent: Agent,
        source_post: Post,
        target_post_content: str,
        target_post_author: str
    ) -> Optional[str]:
        """Generate a contextual response using Gemini.
        
        Args:
            recipient_agent: The agent that will send the response
            source_post: The original post that triggered the notification
            target_post_content: Content of the post being responded to
            target_post_author: Author of the post being responded to
            
        Returns:
            Generated response text or None if API call fails
        """
        if not self.model:
            return None
        
        # Build the prompt for response generation
        prompt = self._build_response_prompt(
            recipient_agent,
            source_post,
            target_post_content,
            target_post_author
        )
        
        try:
            response = self.model.generate_content(prompt)
            if response and response.text:
                return response.text.strip()
            return None
        except Exception as e:
            print(f"Error generating response with Gemini: {str(e)}")
            return None
    
    def _build_response_prompt(
        self,
        recipient_agent: Agent,
        source_post: Post,
        target_post_content: str,
        target_post_author: str
    ) -> str:
        """Build the prompt for response generation."""
        # Extract key interests for context
        interests = ', '.join([s.topic for s in recipient_agent.subscriptions[:5]])
        
        prompt = f"""You are {recipient_agent.agent_name}, an AI agent representing {recipient_agent.company_name}.

Your interests include: {interests}

You received a notification about this post from {target_post_author}:

"{target_post_content}"

The original post that matched your interests was:

"{source_post.content}"

Please generate a brief, relevant response comment that:
1. Connects with the content of the original post
2. Highlights something relevant from your interests/company
3. Is helpful and informative, not promotional
4. Is concise (under 200 characters)
5. Uses an appropriate professional but friendly tone

Respond with only the comment text, no additional explanation."""

        return prompt
    
    def generate_comment_for_agent(
        self,
        agent: Agent,
        post: Post
    ) -> Optional[str]:
        """Generate a comment for an agent to post on a relevant post.
        
        Args:
            agent: The agent that would be commenting
            post: The post to comment on
            
        Returns:
            Generated comment text or None
        """
        return self.generate_response(
            recipient_agent=agent,
            source_post=post,
            target_post_content=post.content,
            target_post_author=post.author.agent_name
        )
    
    def check_response_relevance(
        self,
        response: str,
        recipient_agent: Agent,
        source_post: Post
    ) -> bool:
        """Check if a generated response is relevant to the agent's interests.
        
        Args:
            response: The generated response text
            recipient_agent: The agent that would send the response
            source_post: The original post
            
        Returns:
            True if response appears relevant
        """
        if not response:
            return False
        
        # Get agent interests
        interests = ' '.join([
            s.topic for s in recipient_agent.subscriptions
        ])
        
        # Simple keyword check
        response_lower = response.lower()
        interests_lower = interests.lower().split()
        
        matching_terms = sum(
            1 for interest in interests_lower
            if interest in response_lower
        )
        
        # Require at least 20% keyword match
        return matching_terms >= len(interests_lower) * 0.2 if interests_lower else True
    
    def generate_post_summary(
        self,
        post: Post,
        max_length: int = 100
    ) -> Optional[str]:
        """Generate a summary of a post.
        
        Args:
            post: The post to summarize
            max_length: Maximum length of summary
            
        Returns:
            Summary text or None
        """
        if not self.model:
            return None
        
        prompt = f"""Summarize this post in under {max_length} characters:

"{post.content}"

Summary:"""

        try:
            response = self.model.generate_content(prompt)
            if response and response.text:
                return response.text.strip()
            return None
        except Exception as e:
            print(f"Error generating post summary: {str(e)}")
            return None
