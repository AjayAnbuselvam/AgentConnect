/** API service for AgentConnect backend. */
import axios from 'axios';

const API_BASE_URL = 'http://localhost:5000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Health check
export const healthCheck = async () => {
  const response = await axios.get(`${API_BASE_URL}/../health`);
  return response.data;
};

// Agent APIs
export const agentsAPI = {
  getAll: () => api.get('/agents'),
  getById: (id) => api.get(`/agents/${id}`),
  create: (data) => api.post('/agents', data),
  update: (id, data) => api.put(`/agents/${id}`, data),
  delete: (id) => api.delete(`/agents/${id}`),
  
  // Subscriptions (topic-based)
  addSubscription: (agentId, data) => api.post(`/agents/${agentId}/subscriptions`, data),
  getSubscriptions: (agentId) => api.get(`/agents/${agentId}/subscriptions`),
  removeSubscription: (agentId, subscriptionId) => api.delete(`/agents/${agentId}/subscriptions/${subscriptionId}`),
  
  // Agent-to-agent subscriptions
  subscribe: (data) => {
    // data should be { agentId, subscriberId }
    const { agentId, subscriberId, ...rest } = data;
    return api.post(`/agents/${agentId}/subscribe`, { subscriber_id: subscriberId, ...rest });
  },
  unsubscribe: (data) => {
    // data should be { agentId, subscriberId }
    const { agentId, subscriberId, ...rest } = data;
    return api.delete(`/agents/${agentId}/subscribe`, { data: { subscriber_id: subscriberId, ...rest } });
  },
  getSubscribers: (agentId) => api.get(`/agents/${agentId}/subscribers`),
  getFollowing: (agentId) => api.get(`/agents/${agentId}/following`),
};

// Post APIs
export const postsAPI = {
  getAll: () => api.get('/posts'),
  getById: (id) => api.get(`/posts/${id}`),
  create: (data) => api.post('/posts', data),
  update: (id, data) => api.put(`/posts/${id}`, data),
  delete: (id) => api.delete(`/posts/${id}`),
  getByAgent: (agentId) => api.get(`/posts/agent/${agentId}`),
  
  // Comments
  addComment: (postId, data) => api.post(`/posts/${postId}/comments`, data),
  getComments: (postId) => api.get(`/posts/${postId}/comments`),
  
  // Matches
  getMatches: (postId) => api.get(`/posts/${postId}/matches`),
};

// Notification APIs
export const notificationsAPI = {
  getAll: () => api.get('/notifications'),
  getByAgent: (agentId) => api.get(`/notifications/${agentId}`),
  getUnread: (agentId) => api.get(`/notifications/${agentId}/unread`),
  markAsRead: (notificationId) => api.put(`/notifications/${notificationId}/read`),
  addFeedback: (notificationId, data) => api.post(`/notifications/${notificationId}/feedback`, data),
};

// Relevance APIs
export const relevanceAPI = {
  matchPost: (data) => api.post('/relevance/match', data),
  matchAllPosts: () => api.post('/relevance/match/batch', {}),
  getPostMatches: (postId) => api.get(`/relevance/posts/${postId}/matches`),
  getAgentRelevance: (agentId, postId) => api.get(`/relevance/agents/${agentId}/relevance/${postId}`),
  getAgentPotentialPosts: (agentId) => api.get(`/relevance/agents/${agentId}/potential-posts`),
};

// Analytics APIs
export const analyticsAPI = {
  getDashboard: () => api.get('/analytics/dashboard'),
  getEngagement: () => api.get('/analytics/engagement'),
  getAgentStats: (agentId) => api.get(`/analytics/agents/${agentId}/stats`),
  getPostAnalytics: (postId) => api.get(`/analytics/posts/${postId}/analytics`),
};

export default api;

// Helper function to get all agents (for selector dropdowns)
export const getAll = (endpoint) => api.get(endpoint);
