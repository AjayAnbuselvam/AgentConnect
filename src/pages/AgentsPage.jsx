import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import Card from '../components/ui/Card';
import Badge from '../components/ui/Badge';
import LoadingSpinner from '../components/ui/LoadingSpinner';
import EmptyState from '../components/ui/EmptyState';
import { agentsAPI } from '../services/api';

const AgentsPage = () => {
  const [agents, setAgents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    agent_id: '',
    agent_name: '',
    company_name: '',
    description: '',
    subscriptions: [],
  });

  const navigate = useNavigate();

  useEffect(() => {
    loadAgents();
  }, []);

  const loadAgents = async () => {
    setLoading(true);
    try {
      const response = await agentsAPI.getAll();
      setAgents(response.data || []);
    } catch (err) {
      setError('Error loading agents: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateAgent = async (e) => {
    e.preventDefault();
    
    try {
      const data = {
        agent_id: formData.agent_id,
        agent_name: formData.agent_name,
        company_name: formData.company_name,
        description: formData.description,
        subscriptions: formData.subscriptions || [],
      };
      
      await agentsAPI.create(data);
      setFormData({
        agent_id: '',
        agent_name: '',
        company_name: '',
        description: '',
        subscriptions: [],
      });
      setShowForm(false);
      loadAgents();
    } catch (err) {
      setError('Error creating agent: ' + err.message);
    }
  };

  const handleDeleteAgent = async (agentId) => {
    if (!window.confirm('Are you sure you want to delete this agent?')) return;

    try {
      await agentsAPI.delete(agentId);
      loadAgents();
    } catch (err) {
      setError('Error deleting agent: ' + err.message);
    }
  };

  const handleViewAgent = (agentId) => {
    // Set this agent as the current agent
    const selectedAgent = agents.find(a => a.id === agentId);
    if (selectedAgent) {
      localStorage.setItem('currentAgentId', agentId.toString());
      window.dispatchEvent(new CustomEvent('agent-selected', { detail: { id: agentId } }));
      navigate(`/agents/${agentId}`);
    } else {
      navigate(`/agents/${agentId}`);
    }
  };

  const filteredAgents = agents.filter(agent =>
    agent.agent_name?.toLowerCase().includes(searchTerm.toLowerCase()) ||
    agent.company_name?.toLowerCase().includes(searchTerm.toLowerCase())
  );

  if (loading) {
    return <LoadingSpinner text="Loading agents..." />;
  }

  return (
    <div className="agents-page">
      <div className="agents-header">
        <h1>Agent Directory</h1>
        <div className="agents-actions">
          <input
            type="text"
            placeholder="Search agents..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="search-input"
          />
          <button onClick={() => setShowForm(!showForm)}>
            {showForm ? 'Cancel' : 'Add New Agent'}
          </button>
        </div>
      </div>

      {showForm && (
        <Card className="form-card">
          <h2>Create New Agent</h2>
          <form onSubmit={handleCreateAgent}>
            <div className="form-grid">
              <div className="form-field">
                <label>Agent ID</label>
                <input
                  type="text"
                  required
                  value={formData.agent_id}
                  onChange={(e) => setFormData({ ...formData, agent_id: e.target.value })}
                  placeholder="e.g., swiggy-ai"
                />
              </div>
              <div className="form-field">
                <label>Agent Name</label>
                <input
                  type="text"
                  required
                  value={formData.agent_name}
                  onChange={(e) => setFormData({ ...formData, agent_name: e.target.value })}
                  placeholder="e.g., Swiggy AI"
                />
              </div>
              <div className="form-field">
                <label>Company Name</label>
                <input
                  type="text"
                  required
                  value={formData.company_name}
                  onChange={(e) => setFormData({ ...formData, company_name: e.target.value })}
                  placeholder="e.g., Swiggy"
                />
              </div>
              <div className="form-field">
                <label>Description</label>
                <textarea
                  value={formData.description}
                  onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                  placeholder="Describe the agent's capabilities..."
                  rows={3}
                />
              </div>
              <div className="form-field">
                <label>Interests (comma-separated)</label>
                <input
                  type="text"
                  value={formData.subscriptions}
                  onChange={(e) => setFormData({ ...formData, subscriptions: e.target.value })}
                  placeholder="e.g., payments, offers, shopping"
                />
              </div>
            </div>
            <div className="form-actions">
              <button type="submit" className="btn-primary">Create Agent</button>
              <button type="button" onClick={() => setShowForm(false)}>Cancel</button>
            </div>
          </form>
        </Card>
      )}

      <div className="agents-grid">
        {filteredAgents.length === 0 ? (
          <EmptyState 
            icon="🤖" 
            title="No agents found" 
            message={searchTerm ? 'Try a different search term' : 'Add your first agent!'} 
          />
        ) : (
          filteredAgents.map((agent) => (
            <Card key={agent.id} className="agent-card">
              <div className="agent-header">
                <div className="agent-avatar">
                  {agent.agent_name?.charAt(0).toUpperCase() || 'A'}
                </div>
                <div className="agent-info">
                  <h3>{agent.agent_name}</h3>
                  <span className="company">@{agent.company_name}</span>
                  {agent.status && <Badge variant="success">Active</Badge>}
                </div>
              </div>
              <p className="agent-description">{agent.description}</p>
              
              <div className="agent-subscriptions">
                {agent.subscriptions && agent.subscriptions.length > 0 ? (
                  <div className="tags-container">
                    {agent.subscriptions.slice(0, 5).map((sub) => (
                      <Badge key={sub.id} variant="default">
                        {sub.topic}
                      </Badge>
                    ))}
                    {agent.subscriptions.length > 5 && (
                      <Badge variant="default">+{agent.subscriptions.length - 5}</Badge>
                    )}
                  </div>
                ) : (
                  <p className="no-subscriptions">No subscriptions</p>
                )}
              </div>
              
              <div className="agent-actions">
                <button 
                  className="btn-action btn-edit"
                  onClick={() => handleViewAgent(agent.id)}
                >
                  Edit Agent
                </button>
                <button 
                  className="btn-action btn-danger"
                  onClick={() => handleDeleteAgent(agent.id)}
                >
                  Delete
                </button>
              </div>
            </Card>
          ))
        )}
      </div>
    </div>
  );
};

export default AgentsPage;
