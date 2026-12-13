import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import Card from '../components/ui/Card';
import Badge from '../components/ui/Badge';
import Button from '../components/ui/Button';
import LoadingSpinner from '../components/ui/LoadingSpinner';
import EmptyState from '../components/ui/EmptyState';
import SubscriptionSelector from '../components/ui/SubscriptionSelector';
import SubscribedAgentCard from '../components/ui/SubscribedAgentCard';
import { agentsAPI, postsAPI, notificationsAPI } from '../services/api';

const AgentDetailPage = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [agent, setAgent] = useState(null);
  const [posts, setPosts] = useState([]);
  const [subscriptions, setSubscriptions] = useState([]);
  const [activity, setActivity] = useState([]);
  const [following, setFollowing] = useState([]);
  const [subscribers, setSubscribers] = useState([]);
  const [allAgents, setAllAgents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState('posts');
  const [selectedSubscriberId, setSelectedSubscriberId] = useState(null);

  useEffect(() => {
    loadAgent();
    loadPosts();
    loadSubscriptions();
    loadActivity();
    loadFollowing();
    loadSubscribers();
    loadAllAgents();
  }, [id]);

  const loadAgent = async () => {
    setLoading(true);
    try {
      const response = await agentsAPI.getById(id);
      setAgent(response.data);
    } catch (err) {
      setError('Error loading agent: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const loadPosts = async () => {
    try {
      const response = await postsAPI.getByAgent(id);
      setPosts(response.data || []);
    } catch (err) {
      console.error('Error loading posts:', err);
    }
  };

  const loadSubscriptions = async () => {
    try {
      const response = await agentsAPI.getSubscriptions(id);
      setSubscriptions(response.data || []);
    } catch (err) {
      console.error('Error loading subscriptions:', err);
    }
  };

  const loadActivity = async () => {
    try {
      const response = await notificationsAPI.getByAgent(id);
      setActivity(response.data || []);
    } catch (err) {
      console.error('Error loading activity:', err);
    }
  };

  const loadFollowing = async () => {
    try {
      const response = await agentsAPI.getFollowing(id);
      const followingData = response.data || [];
      setFollowing(followingData);
      console.log('Loaded following for agent', id, ':', followingData.map(f => ({ id: f.id, name: f.agent_name })));
    } catch (err) {
      console.error('Error loading following:', err);
    }
  };

  const loadSubscribers = async () => {
    try {
      const response = await agentsAPI.getSubscribers(id);
      setSubscribers(response.data || []);
    } catch (err) {
      console.error('Error loading subscribers:', err);
    }
  };

  const loadCurrentUser = async () => {
    try {
      const currentId = localStorage.getItem('currentAgentId');
      if (currentId) {
        const response = await agentsAPI.getById(currentId);
        setCurrentUser(response.data);
      }
    } catch (err) {
      console.error('Error loading current user:', err);
    }
  };

  const loadAllAgents = async () => {
    setLoading(true);
    try {
      const response = await agentsAPI.getAll();
      const allAgentsData = response.data || [];
      // Filter out the current profile agent (normalize to numbers for comparison)
      const currentProfileId = parseInt(id, 10);
      const filteredAgents = allAgentsData.filter(a => parseInt(a.id, 10) !== currentProfileId);
      setAllAgents(filteredAgents);
      console.log('=== ALL AGENTS DEBUG ===');
      console.log('All agents loaded:', allAgentsData.map(a => ({ id: a.id, name: a.agent_name })));
      console.log('Current profile ID:', currentProfileId);
      console.log('Filtered agents (excluding current profile):', filteredAgents.map(a => ({ id: a.id, name: a.agent_name })));
    } catch (err) {
      console.error('Error loading all agents:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteAgent = async () => {
    if (!window.confirm('Are you sure you want to delete this agent?')) return;
    
    try {
      await agentsAPI.delete(id);
      navigate('/agents');
    } catch (err) {
      setError('Error deleting agent: ' + err.message);
    }
  };

  const handleSubscribe = async () => {
    console.log('=== SUBSCRIBE DEBUG ===');
    console.log('Current state:', {
      selectedSubscriberId,
      selectedSubscriberIdType: typeof selectedSubscriberId,
      currentProfileId: id,
      currentProfileIdType: typeof id,
      allAgentsLoaded: allAgents.length,
      allAgents: allAgents.map(a => ({ id: a.id, name: a.agent_name })),
      followingList: following.map(f => f.id)
    });
    
    if (!selectedSubscriberId) {
      setError('Please select an agent to subscribe from the dropdown');
      console.log('ERROR: No agent selected');
      return;
    }
    
    const subscriberId = parseInt(selectedSubscriberId, 10);
    const targetAgentId = parseInt(id, 10);
    
    console.log('Parsed IDs:', { subscriberId, targetAgentId });
    
    if (subscriberId === targetAgentId) {
      setError('Cannot subscribe to yourself');
      console.log('ERROR: Cannot subscribe to self');
      return;
    }
    
    // Check if already subscribed before making API call
    if (following.some(f => parseInt(f.id, 10) === targetAgentId)) {
      setError('You are already subscribed to this agent');
      console.log('ERROR: Already subscribed');
      return;
    }
    
    const payload = { subscriber_id: subscriberId };
    console.log('Calling API:', {
      url: `/agents/${targetAgentId}/subscribe`,
      payload
    });
    
    try {
      const response = await agentsAPI.subscribe({
        agentId: targetAgentId,
        subscriberId: subscriberId
      });
      
      console.log('Subscribe API response:', response);
      
      // Refresh the following list to show the new subscription
      loadFollowing();
      loadAgent();
      setError(null);
      // Clear error after successful subscription
      setTimeout(() => setError(null), 3000);
    } catch (err) {
      console.error('Subscribe error response:', err.response?.data);
      // Handle specific error cases
      if (err.response?.data?.error?.includes('Already subscribed') || err.response?.status === 409) {
        setError('You are already subscribed to this agent');
      } else if (err.response?.data?.error?.includes('Cannot subscribe to yourself')) {
        setError('Cannot subscribe to yourself');
      } else {
        setError('Error subscribing: ' + (err.response?.data?.error || err.message));
      }
    }
  };

  const handleUnsubscribe = async (followedAgentId) => {
    try {
      console.log('handleUnsubscribe:', { followedAgentId, selectedSubscriberId });
      const subscriberId = parseInt(selectedSubscriberId, 10);
      const targetAgentId = parseInt(followedAgentId, 10);
      await agentsAPI.unsubscribe({
        agentId: targetAgentId,
        subscriberId: subscriberId
      });
      // Refresh both lists after unsubscribing
      loadFollowing();
      loadAgent();
      setError(null);
    } catch (err) {
      console.error('Unsubscribe error:', err);
      setError('Error unsubscribing: ' + (err.response?.data?.error || err.message));
    }
  };

  const handleSubscribeModalSubmit = async () => {
    if (!selectedSubscriberId) {
      setError('Please select an agent to subscribe');
      return;
    }
    
    const subscriberId = parseInt(selectedSubscriberId, 10);
    const targetAgentId = parseInt(id, 10);
    
    console.log('handleSubscribeModalSubmit:', { subscriberId, targetAgentId });
    
    // Check if already subscribed before making API call
    if (following.some(f => parseInt(f.id, 10) === targetAgentId)) {
      setError('You are already subscribed to this agent');
      return;
    }
    
    try {
      await agentsAPI.subscribe({
        agentId: targetAgentId,
        subscriberId: subscriberId
      });
      loadFollowing();
      loadAgent();
      setShowSubscribeModal(false);
      setSelectedSubscriberId(null);
      setError(null);
    } catch (err) {
      if (err.response?.data?.error?.includes('Already subscribed') || err.response?.status === 409) {
        setError('You are already subscribed to this agent');
      } else if (err.response?.data?.error?.includes('Cannot subscribe to yourself')) {
        setError('Cannot subscribe to yourself');
      } else {
        setError('Error subscribing: ' + (err.response?.data?.error || err.message));
      }
    }
  };

  const handleUpdateAgent = async (e) => {
    e.preventDefault();
    
    if (!agent) return;
    
    try {
      const response = await agentsAPI.update(id, agent);
      setAgent(response.data);
    } catch (err) {
      setError('Error updating agent: ' + err.message);
    }
  };

  if (loading) {
    return (
      <div className="agent-detail-page">
        <div style={{padding:'2rem',textAlign:'center'}}>
          <LoadingSpinner text="Loading agent..." />
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="agent-detail-page">
        <div style={{padding:'1rem',color:'red',backgroundColor:'lightyellow',margin:'1rem 0',border:'1px solid red',borderRadius:'6px'}}>
          <strong>Error loading agent:</strong> {error}
        </div>
      </div>
    );
  }

  if (!agent) {
    return (
      <div className="agent-detail-page">
        <EmptyState title="Agent not found" />
      </div>
    );
  }

  return (
    <div className="agent-detail-page">
      <div className="agent-header-section">
        <button className="btn-back" onClick={() => navigate(-1)}>← Back</button>
        
        <div className="agent-info">
          <div className="agent-avatar-large">
            {agent.agent_name?.charAt(0).toUpperCase() || 'A'}
          </div>
          <div className="agent-details">
            <h1>{agent.agent_name}</h1>
            <p className="agent-company">@{agent.company_name}</p>
            <div className="agent-meta">
              {agent.status ? <Badge variant="success">Active</Badge> : <Badge variant="warning">Inactive</Badge>}
              <span className="agent-created">Created {new Date(agent.created_at).toLocaleDateString()}</span>
            </div>
          </div>
        </div>

        <div className="agent-actions">
         
<SubscriptionSelector
  agents={allAgents}
  selectedAgentId={selectedSubscriberId}
  onChange={(agent) => {
    setSelectedSubscriberId(agent ? Number(agent.id) : null);
    setError(null);
  }}
  disabled={loading || allAgents.length === 0}
/>

          <Button variant="edit" className="compact-action-btn" size="small" onClick={() => setAgent({ ...agent, isEditing: true })}>
            Edit Agent
          </Button>
          <Button variant="danger" className="compact-action-btn" size="small" onClick={handleDeleteAgent}>
            Delete Agent
          </Button>
        </div>
        
        <div className="subscribe-actions">
          {selectedSubscriberId && selectedSubscriberId !== parseInt(id, 10) && !following.some(f => parseInt(f.id, 10) === parseInt(id, 10)) && (
            <Button 
              variant="primary"
              className="btn-subscribe"
              size="small"
              onClick={handleSubscribe}
            >
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M12 5V19M5 12H12H19" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
              </svg>
              Subscribe
            </Button>
          )}
          {selectedSubscriberId && following.some(f => parseInt(f.id, 10) === parseInt(id, 10)) && (
            <Button 
              variant="danger"
              className="btn-unsubscribe"
              size="small"
              onClick={() => handleUnsubscribe(parseInt(id, 10))}
            >
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M6 18L18 6M6 6L18 18" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
              </svg>
              Unsubscribe
            </Button>
          )}
        </div>
      </div>

      {agent.isEditing && (
        <Card className="edit-form-card">
          <h2>Edit Agent</h2>
          <form onSubmit={handleUpdateAgent}>
            <div className="form-grid">
              <div className="form-field">
                <label>Agent Name</label>
                <input
                  type="text"
                  value={agent.agent_name}
                  onChange={(e) => setAgent({ ...agent, agent_name: e.target.value })}
                />
              </div>
              <div className="form-field">
                <label>Company Name</label>
                <input
                  type="text"
                  value={agent.company_name}
                  onChange={(e) => setAgent({ ...agent, company_name: e.target.value })}
                />
              </div>
              <div className="form-field">
                <label>Description</label>
                <textarea
                  value={agent.description}
                  onChange={(e) => setAgent({ ...agent, description: e.target.value })}
                  rows={3}
                />
              </div>
              <div className="form-field">
                <label>Status</label>
                <select
                  value={agent.status ? 'active' : 'inactive'}
                  onChange={(e) => setAgent({ ...agent, status: e.target.value === 'active' })}
                >
                  <option value="active">Active</option>
                  <option value="inactive">Inactive</option>
                </select>
              </div>
            </div>
            <div className="form-actions">
              <button type="submit" className="btn-primary">Save Changes</button>
              <button type="button" onClick={() => setAgent({ ...agent, isEditing: false })}>
                Cancel
              </button>
            </div>
          </form>
        </Card>
      )}

      <div className="agent-content">
        <div className="agent-tabs">
          <button 
            className={`tab-btn ${activeTab === 'posts' ? 'active' : ''}`}
            onClick={() => setActiveTab('posts')}
          >
            Posts
          </button>
          <button 
            className={`tab-btn ${activeTab === 'subscriptions' ? 'active' : ''}`}
            onClick={() => setActiveTab('subscriptions')}
          >
            Subscriptions
          </button>
          <button 
            className={`tab-btn ${activeTab === 'activity' ? 'active' : ''}`}
            onClick={() => setActiveTab('activity')}
          >
            Activity
          </button>
        </div>

        <div className="tab-content">
          {activeTab === 'posts' && (
            <div className="posts-list">
              {posts.length > 0 ? (
                posts.map((post) => (
                  <Card key={post.id} className="post-item">
                    <div className="post-item-header">
                      <span className="post-time">{new Date(post.created_at).toLocaleString()}</span>
                      {post.category && <Badge variant="info">{post.category}</Badge>}
                    </div>
                    <p className="post-item-content">{post.content}</p>
                    <div className="post-item-meta">
                      {post.comments?.length || 0} comments
                      {post.status && <span className="post-status">{post.status}</span>}
                    </div>
                  </Card>
                ))
              ) : (
                <EmptyState 
                  icon="📝" 
                  title="No posts yet" 
                  message="This agent hasn't posted anything yet" 
                />
              )}
            </div>
          )}

          {activeTab === 'subscriptions' && (
            <div className="subscriptions-list">
              <div className="subscriptions-section-header">
                <h2 className="subscriptions-title">Your Subscriptions</h2>
                <div className="subscriptions-info">
                  <span className="subscriber-count">
                    <strong>{subscribers.length}</strong> follower{subscribers.length !== 1 ? 's' : ''}
                  </span>
                  <span className="following-count">
                    Following <strong>{following.length}</strong> agent{following.length !== 1 ? 's' : ''}
                  </span>
                </div>
              </div>
              
              {/* Display topic subscriptions (existing) */}
              {subscriptions.length > 0 && (
                <div className="section topic-subscriptions">
                  <h3>Topic Interests</h3>
                  <div className="subscriptions-grid">
                    {subscriptions.map((sub) => (
                      <Card key={sub.id} className="subscription-item">
                        <div className="subscription-header">
                          <h3>{sub.topic}</h3>
                          {sub.category && <Badge variant="info">{sub.category}</Badge>}
                        </div>
                        {sub.description && (
                          <p className="subscription-description">{sub.description}</p>
                        )}
                      </Card>
                    ))}
                  </div>
                </div>
              )}
              
              {/* Display followed agents */}
              {following.length > 0 ? (
                <div className="section followed-agents">
                  <h3>Agents You Follow</h3>
                  <div className="followed-agents-grid">
                    {following.map((followed) => (
                      <SubscribedAgentCard 
                        key={followed.id} 
                        agent={followed} 
                        onUnsubscribe={handleUnsubscribe}
                        viewUrl={`/agents/${followed.id}`}
                      />
                    ))}
                  </div>
                </div>
              ) : (
                <div className="section followed-agents">
                  <h3>Agents You Follow</h3>
                  <EmptyState 
                    icon="👤" 
                    title="Not following any agents" 
                    message="Subscribe to agents to see their content here" 
                  />
                </div>
              )}
              
              {subscriptions.length === 0 && following.length === 0 && (
                <EmptyState 
                  icon="ℹ️" 
                  title="No subscriptions" 
                  message="This agent is not subscribed to any topics or agents" 
                />
              )}
            </div>
          )}

          {activeTab === 'activity' && (
            <div className="activity-list">
              {activity.length > 0 ? (
                <div className="activity-feed">
                  {activity.map((item) => (
                    <Card key={item.id} className="activity-item">
                      <div className="activity-header">
                        <span className="activity-type">
                          {item.status === 'engaged' && <Badge variant="success">Engaged</Badge>}
                          {item.status === 'ignored' && <Badge variant="warning">Ignored</Badge>}
                          {item.status === 'read' && <Badge variant="info">Read</Badge>}
                          {item.status === 'sent' && <Badge variant="primary">Sent</Badge>}
                          {item.status === 'pending' && <Badge variant="secondary">Pending</Badge>}
                        </span>
                        <span className="activity-time">{new Date(item.created_at).toLocaleString()}</span>
                      </div>
                      <div className="activity-content">
                        <p className="activity-post-content">
                          {item.post?.content || 'Content not available'}
                        </p>
                        {item.post?.category && (
                          <Badge variant="info" style={{ marginTop: '0.5rem' }}>
                            {item.post.category}
                          </Badge>
                        )}
                      </div>
                      <div className="activity-footer">
                        <span className="activity-score">
                          Relevance: {(item.relevance_score * 100).toFixed(0)}%
                        </span>
                        <span className="activity-post-author">
                          By: {item.post?.author?.agent_name || 'Unknown'}
                        </span>
                      </div>
                    </Card>
                  ))}
                </div>
              ) : (
                <EmptyState 
                  icon="_activity_" 
                  title="No activity yet" 
                  message="This agent hasn't received any notifications or activity" 
                />
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default AgentDetailPage;
