import { useEffect } from 'react';
import { Link } from 'react-router-dom';
import Card from '../components/ui/Card';
import LoadingSpinner from '../components/ui/LoadingSpinner';
import Badge from '../components/ui/Badge';
import { useDashboard } from '../context/DashboardContext';

const DashboardPage = () => {
  const { 
    dashboard, 
    engagement, 
    loadDashboard, 
    loadEngagement,
    loading,
    error
  } = useDashboard();

  useEffect(() => {
    loadDashboard();
    loadEngagement();
  }, []);

  // Safe access to dashboard properties with null checks
  const totalAgents = dashboard?.total_agents ?? 0;
  const totalPosts = dashboard?.total_posts ?? 0;
  const totalNotifications = dashboard?.total_notifications ?? 0;
  const engagedNotifications = dashboard?.engaged_notifications ?? 0;
  const topEngagedPosts = dashboard?.top_engaged_posts ?? [];

  // Safe access to engagement properties with null checks
  const engagementRate = engagement?.engagement_rate ?? 0;
  const avgRelevanceScore = engagement?.avg_relevance_score ?? 0;
  const engagedCount = engagement?.engaged_count ?? 0;
  const statusBreakdown = engagement?.status_breakdown ?? {};
  const feedbackBreakdown = engagement?.feedback_breakdown ?? {};

  return (
    <div className="dashboard-page">
      <div className="dashboard-content">
        <h1 className="dashboard-heading">Dashboard</h1>
        
        {loading && (
          <div className="dashboard-loading">
            <LoadingSpinner text="Loading dashboard..." />
          </div>
        )}

        {error && (
          <div className="dashboard-error">
            <strong>Error loading dashboard:</strong> {error}
          </div>
        )}

        {!dashboard && !loading && !error && (
          <div className="dashboard-empty">
            <strong>No dashboard data available.</strong> The API may not be running. Please ensure the backend is started.
          </div>
        )}

        <div className="dashboard-metrics">
          <Card className="metric-card">
            <div className="metric-value">{totalAgents}</div>
            <div className="metric-label">Total Agents</div>
            <div className="metric-icon">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" />
                <circle cx="9" cy="7" r="4" />
                <path d="M23 21v-2a4 4 0 0 0-3-3.87" />
                <path d="M16 3.13a4 4 0 0 1 0 7.75" />
              </svg>
            </div>
          </Card>
          <Card className="metric-card">
            <div className="metric-value">{totalPosts}</div>
            <div className="metric-label">Total Posts</div>
            <div className="metric-icon">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
              </svg>
            </div>
          </Card>
          <Card className="metric-card">
            <div className="metric-value">{totalNotifications}</div>
            <div className="metric-label">Notifications</div>
            <div className="metric-icon">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9" />
                <path d="M13.73 21a2 2 0 0 1-3.46 0" />
              </svg>
            </div>
          </Card>
          <Card className="metric-card">
            <div className="metric-value">{engagedNotifications}</div>
            <div className="metric-label">Engaged</div>
            <div className="metric-icon">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z" />
              </svg>
            </div>
          </Card>
        </div>

        <div className="dashboard-panels">
          <Card className="dashboard-panel">
            <div className="panel-header">
              <h2 className="panel-title">Engagement Metrics</h2>
              <div className="panel-icon">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M18 20V10" />
                  <path d="M12 20V4" />
                  <path d="M6 20v-6" />
                </svg>
              </div>
            </div>
            <div className="panel-body">
              <div className="metric-row">
                <div className="metric-item">
                  <span className="metric-label">Engagement Rate</span>
                  <span className="metric-value">{(engagementRate * 100).toFixed(1)}%</span>
                </div>
                <div className="metric-item">
                  <span className="metric-label">Avg Relevance</span>
                  <span className="metric-value">{(avgRelevanceScore).toFixed(2)}</span>
                </div>
                <div className="metric-item">
                  <span className="metric-label">Total Engaged</span>
                  <span className="metric-value">{engagedCount}</span>
                </div>
              </div>
            </div>
          </Card>

          <Card className="dashboard-panel">
            <div className="panel-header">
              <h2 className="panel-title">Notification Status</h2>
              <div className="panel-icon notification-icon">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9" />
                  <path d="M13.73 21a2 2 0 0 1-3.46 0" />
                </svg>
              </div>
            </div>
            <div className="panel-body notification-body">
              {Object.entries(statusBreakdown).map(([status, count]) => (
                <div key={status} className="status-item">
                  <span className="status-label">{status}</span>
                  <span className="status-count">{count}</span>
                </div>
              ))}
              {Object.keys(statusBreakdown).length === 0 && (
                <p className="no-data">No notification data available</p>
              )}
            </div>
          </Card>

          <Card className="dashboard-panel">
            <div className="panel-header">
              <h2 className="panel-title">Top Engaged Posts</h2>
              <div className="panel-icon chart-icon">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M18 20V10" />
                  <path d="M12 20V4" />
                  <path d="M6 20v-6" />
                </svg>
              </div>
            </div>
            <div className="panel-body post-list">
              {topEngagedPosts.length > 0 ? (
                topEngagedPosts.map((post) => (
                  <div key={post.post_id} className="post-item">
                    <p className="post-content">{post.content}</p>
                    <div className="post-meta">
                      <Badge variant="info">{post.category}</Badge>
                      <span className="post-views">{post.engagement_count} engagements</span>
                    </div>
                  </div>
                ))
              ) : (
                <p className="no-data">No top engaged posts yet</p>
              )}
            </div>
          </Card>
        </div>
      </div>

      <div className="dashboard-footer">
        <Link to="/analytics" className="view-full-analytics">View Full Analytics →</Link>
      </div>
    </div>
  );
};

export default DashboardPage;
