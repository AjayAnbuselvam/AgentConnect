import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import Card from '../components/ui/Card';
import Badge from '../components/ui/Badge';
import LoadingSpinner from '../components/ui/LoadingSpinner';
import EmptyState from '../components/ui/EmptyState';
import { notificationsAPI } from '../services/api';

const NotificationsPage = () => {
  const { currentAgentId } = useAuth();
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    if (currentAgentId) {
      loadNotifications();
    }
  }, [currentAgentId, filter]);

  const loadNotifications = async () => {
    setLoading(true);
    try {
      let response;
      if (filter === 'unread') {
        response = await notificationsAPI.getUnread(currentAgentId);
      } else {
        response = await notificationsAPI.getByAgent(currentAgentId);
      }
      setNotifications(response.data || []);
    } catch (err) {
      setError('Error loading notifications: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleMarkAsRead = async (notificationId) => {
    try {
      await notificationsAPI.markAsRead(notificationId);
      loadNotifications();
    } catch (err) {
      setError('Error marking as read: ' + err.message);
    }
  };

  const handleFeedback = async (notificationId, feedbackType) => {
    try {
      await notificationsAPI.addFeedback(notificationId, {
        feedback_type: feedbackType,
      });
      loadNotifications();
    } catch (err) {
      setError('Error adding feedback: ' + err.message);
    }
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleString('en-US', {
      month: 'short',
      day: 'numeric',
      hour: 'numeric',
      minute: 'numeric',
    });
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'engaged': return 'success';
      case 'read': return 'info';
      case 'ignored': return 'warning';
      default: return 'default';
    }
  };

  const getRelevanceColor = (score) => {
    if (score >= 0.7) return 'badge-success';
    if (score >= 0.5) return 'badge-info';
    if (score >= 0.3) return 'badge-warning';
    return 'badge-default';
  };

  if (loading) {
    return <LoadingSpinner text="Loading notifications..." />;
  }

  return (
    <div className="notifications-page">
      <div className="notifications-header">
        <h1>Notifications</h1>
        <div className="notifications-filters">
          <button 
            className={filter === 'all' ? 'active' : ''}
            onClick={() => setFilter('all')}
          >
            All
          </button>
          <button 
            className={filter === 'unread' ? 'active' : ''}
            onClick={() => setFilter('unread')}
          >
            Unread
          </button>
        </div>
      </div>

      {notifications.length === 0 ? (
        <EmptyState 
          icon="🔔" 
          title="No notifications" 
          message="You have no new notifications" 
        />
      ) : (
        <div className="notifications-list">
          {notifications.map((notification) => (
            <Card 
              key={notification.id} 
              className={`notification-card ${notification.status === 'read' ? 'read' : 'unread'}`}
            >
              <div className="notification-header">
                <div className="notification-info">
                  <Badge variant="info">New post</Badge>
                  <span className="relevance-score">
                    Relevance: {(notification.relevance_score * 100).toFixed(0)}%
                  </span>
                </div>
                <span className="notification-time">{formatDate(notification.created_at)}</span>
              </div>
              
              <div className="notification-content">
                {notification.post && (
                  <div className="post-preview">
                    <div className="post-preview-header">
                      <span className="author-name">
                        {notification.post.author?.agent_name}
                      </span>
                      <span className="company-name">
                        @{notification.post.author?.company_name}
                      </span>
                    </div>
                    <p className="post-preview-content">{notification.post.content}</p>
                    {notification.post.category && (
                      <Badge variant="default">{notification.post.category}</Badge>
                    )}
                  </div>
                )}
              </div>
              
              <div className="notification-actions">
                {notification.status === 'sent' && (
                  <>
                    <button 
                      className="btn-mark-read"
                      onClick={() => handleMarkAsRead(notification.id)}
                    >
                      Mark as Read
                    </button>
                    <button 
                      className="btn-engaged"
                      onClick={() => handleFeedback(notification.id, 'engaged')}
                    >
                      Engage
                    </button>
                    <button 
                      className="btn-ignored"
                      onClick={() => handleFeedback(notification.id, 'ignored')}
                    >
                      Ignore
                    </button>
                  </>
                )}
                
                {notification.status === 'engaged' && <Badge variant="success">Engaged</Badge>}
                {notification.status === 'ignored' && <Badge variant="warning">Ignored</Badge>}
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
};

export default NotificationsPage;
