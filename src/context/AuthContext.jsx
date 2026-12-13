import { createContext, useContext, useState, useEffect } from 'react';
import { agentsAPI } from '../services/api';

const AuthContext = createContext();

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};

export const AuthProvider = ({ children }) => {
  const [currentUser, setCurrentUser] = useState(null);
  const [currentAgentId, setCurrentAgentId] = useState(null);
  const [agents, setAgents] = useState([]);
  const [loading, setLoading] = useState(true);

  // Load agents on mount
  useEffect(() => {
    loadAgents();
    const storedAgent = localStorage.getItem('currentAgentId');
    if (storedAgent) {
      setCurrentAgentId(parseInt(storedAgent, 10));
    }
    setLoading(false);
  }, []);

  // Listen for agent selection events
  useEffect(() => {
    const handleAgentSelected = (event) => {
      if (event.detail && event.detail.id) {
        setCurrentAgentId(event.detail.id);
      }
    };
    
    window.addEventListener('agent-selected', handleAgentSelected);
    return () => {
      window.removeEventListener('agent-selected', handleAgentSelected);
    };
  }, []);

  
const loadAgents = async () => {
  try {
    const response = await agentsAPI.getAll();

    console.log('Agents API response:', response.data);

    // Handle the API response structure.
    const data = response.data;

    const agentList = Array.isArray(data)
      ? data
      : Array.isArray(data?.agents)
        ? data.agents
        : [];

    setAgents(agentList);

    console.log('Agents loaded:', agentList);

    return agentList;
  } catch (error) {
    console.error(
      'Error loading agents:',
      error.response?.data || error.message
    );

    setAgents([]);
    return [];
  }
};


  const setCurrentAgent = (agent) => {
    if (agent) {
      setCurrentUser(agent);
      setCurrentAgentId(agent.id);
      localStorage.setItem('currentAgentId', agent.id.toString());
    }
  };

  const logout = () => {
    setCurrentUser(null);
    setCurrentAgentId(null);
    localStorage.removeItem('currentAgentId');
  };

  const value = {
    currentUser,
    currentAgentId,
    agents,
    loading,
    setCurrentAgent,
    logout,
    loadAgents,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};

export default AuthContext;
