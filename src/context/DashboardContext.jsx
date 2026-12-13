import { createContext, useContext, useReducer, useEffect, useCallback } from 'react';
import { postsAPI, notificationsAPI, relevanceAPI, analyticsAPI } from '../services/api';
import { useAuth } from './AuthContext';

const DashboardContext = createContext();

const initialState = {
  dashboard: null,
  engagement: null,
  posts: [],
  notifications: [],
  loading: false,
  error: null,
};

function dashboardReducer(state, action) {
  switch (action.type) {
    case 'SET_LOADING':
      return { ...state, loading: true, error: null };
    case 'SET_DASHBOARD':
      return { ...state, dashboard: action.payload, loading: false };
    case 'SET_ENGAGEMENT':
      return { ...state, engagement: action.payload, loading: false };
    case 'SET_POSTS':
      return { ...state, posts: action.payload, loading: false };
    case 'SET_NOTIFICATIONS':
      return { ...state, notifications: action.payload, loading: false };
    case 'SET_ERROR':
      return { ...state, error: action.payload, loading: false };
    case 'CLEAR_ERROR':
      return { ...state, error: null };
    default:
      return state;
  }
}

export const useDashboard = () => {
  const context = useContext(DashboardContext);
  if (!context) {
    throw new Error('useDashboard must be used within DashboardProvider');
  }
  return context;
};

export const DashboardProvider = ({ children }) => {
  const [state, dispatch] = useReducer(dashboardReducer, initialState);
  const { currentAgentId } = useAuth();

  const loadDashboard = useCallback(async () => {
    dispatch({ type: 'SET_LOADING' });
    try {
      const response = await analyticsAPI.getDashboard();
      dispatch({ type: 'SET_DASHBOARD', payload: response.data });
    } catch (error) {
      dispatch({ type: 'SET_ERROR', payload: error.message });
    }
  }, []);

  const loadEngagement = useCallback(async () => {
    dispatch({ type: 'SET_LOADING' });
    try {
      const response = await analyticsAPI.getEngagement();
      dispatch({ type: 'SET_ENGAGEMENT', payload: response.data });
    } catch (error) {
      dispatch({ type: 'SET_ERROR', payload: error.message });
    }
  }, []);

  const loadPosts = useCallback(async () => {
    dispatch({ type: 'SET_LOADING' });
    try {
      const response = await postsAPI.getAll();
      dispatch({ type: 'SET_POSTS', payload: response.data });
    } catch (error) {
      dispatch({ type: 'SET_ERROR', payload: error.message });
    }
  }, []);

  const loadNotifications = useCallback(async () => {
    if (!currentAgentId) return;
    
    dispatch({ type: 'SET_LOADING' });
    try {
      const response = await notificationsAPI.getByAgent(currentAgentId);
      dispatch({ type: 'SET_NOTIFICATIONS', payload: response.data });
    } catch (error) {
      dispatch({ type: 'SET_ERROR', payload: error.message });
    }
  }, [currentAgentId]);

  const refreshAll = useCallback(() => {
    loadDashboard();
    loadEngagement();
    loadPosts();
    loadNotifications();
  }, [loadDashboard, loadEngagement, loadPosts, loadNotifications]);

  const value = {
    ...state,
    currentAgentId,
    refreshAll,
    loadDashboard,
    loadEngagement,
    loadPosts,
    loadNotifications,
  };

  return (
    <DashboardContext.Provider value={value}>
      {children}
    </DashboardContext.Provider>
  );
};

export default DashboardContext;
