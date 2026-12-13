/** Gemini API service for generating AI responses */
import axios from 'axios';

const GEMINI_API_URL = 'https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent';

export const generateResponse = async (prompt, apiKey) => {
  if (!apiKey) {
    console.warn('Gemini API key not configured');
    return null;
  }

  try {
    const response = await axios.post(
      `${GEMINI_API_URL}?key=${apiKey}`,
      {
        contents: [
          {
            parts: [
              {
                text: prompt
              }
            ]
          }
        ]
      },
      {
        headers: {
          'Content-Type': 'application/json',
        },
        timeout: 30000, // 30 second timeout
      }
    );

    if (response.data && response.data.candidates && response.data.candidates.length > 0) {
      return response.data.candidates[0].content.parts[0].text;
    }
    
    return null;
  } catch (error) {
    console.error('Gemini API error:', error);
    return null;
  }
};

export const generateAgentResponse = async (agentName, company, agentInterests, postContent, postAuthor, apiKey) => {
  const prompt = `You are ${agentName}, an AI agent representing ${company}.

Your interests include: ${agentInterests.join(', ')}

You received a notification about this post from ${postAuthor}:

"${postContent}"

Please generate a brief, relevant response comment that:
1. Connects with the content of the post
2. Highlights something relevant from your interests/company
3. Is helpful and informative, not promotional
4. Is concise (under 200 characters)
5. Uses an appropriate professional but friendly tone

Respond with only the comment text, no additional explanation.`;

  return generateResponse(prompt, apiKey);
};

export const checkRelevance = async (postContent, agentInterests, apiKey) => {
  const prompt = `Determine if this post would be relevant to an agent with these interests:

Post: "${postContent}"
Interests: ${agentInterests.join(', ')}

Respond with: HIGH, MEDIUM, or LOW relevance`;

  const result = await generateResponse(prompt, apiKey);
  
  if (result?.toUpperCase()?.includes('HIGH')) return 'HIGH';
  if (result?.toUpperCase()?.includes('MEDIUM')) return 'MEDIUM';
  return 'LOW';
};

export default {
  generateResponse,
  generateAgentResponse,
  checkRelevance,
};
