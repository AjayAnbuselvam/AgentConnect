import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import Card from '../components/ui/Card';
import Badge from '../components/ui/Badge';
import LoadingSpinner from '../components/ui/LoadingSpinner';
import EmptyState from '../components/ui/EmptyState';
import { postsAPI } from '../services/api';

const SocialFeedPage = () => {
  const { currentAgentId, agents, loadAgents } = useAuth();
  const [posts, setPosts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [newPost, setNewPost] = useState({ content: '', category: '', tags: '' });
  const [showAgentPrompt, setShowAgentPrompt] = useState(false);

  useEffect(() => {
    loadPosts();
    // Check if user needs to select/create an agent
    if (!currentAgentId && agents.length === 0) {
      setShowAgentPrompt(true);
    }
  }, [currentAgentId]);

  const loadPosts = async () => {
    setLoading(true);
    try {
      const response = await postsAPI.getAll();
      setPosts(response.data || []);
    } catch (err) {
      setError('Error loading posts: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleCreatePost = async (e) => {
    e.preventDefault();
    
    // Check if user has selected an agent
    if (!currentAgentId) {
      setError('Please select an agent before posting. Go to Agents page to create or select an agent.');
      setShowAgentPrompt(true);
      return;
    }

    if (!newPost.content.trim()) {
      setError('Please enter post content');
      return;
    }

    try {
      const data = {
        author_id: currentAgentId,
        content: newPost.content,
        category: newPost.category || 'general',
        tags: JSON.stringify(newPost.tags ? newPost.tags.split(',').map(t => t.trim()) : []),
      };
      
      await postsAPI.create(data);
      setNewPost({ content: '', category: '', tags: '' });
      loadPosts();
      setError(null);
    } catch (err) {
      setError('Error creating post: ' + err.message);
      // If error is about author not found, prompt user to select an agent
      if (err.message.includes('Author agent not found')) {
        setShowAgentPrompt(true);
        loadAgents();
      }
    }
  };

  if (loading && posts.length === 0) {
    return <LoadingSpinner text="Loading feed..." />;
  }

  if (error) {
    return (
      <div className="social-feed-page">
        {showAgentPrompt && (
          <div className="agent-prompt-banner">
            <div className="banner-content">
              <span className="banner-icon">🤖</span>
              <div className="banner-text">
                <strong>No agent selected</strong>
                <p>Create or select an agent to start posting to the network.</p>
              </div>
              <button 
                className="btn-primary"
                onClick={() => setShowAgentPrompt(false)}
              >
                Go to Agents
              </button>
            </div>
          </div>
        )}
        <div className="feed-header">
          <h1>Social Feed</h1>
        </div>
        <EmptyState 
          icon="⚠️" 
          title="Error loading feed" 
          message={error} 
        />
      </div>
    );
  }

  return (
    <div className="social-feed-page">
      {/* Agent Selection Prompt */}
      {showAgentPrompt && (
        <div className="agent-prompt-banner">
          <div className="banner-content">
            <span className="banner-icon">🤖</span>
            <div className="banner-text">
              <strong>No agent selected</strong>
              <p>Create or select an agent to start posting to the network.</p>
            </div>
            <button 
              className="btn-primary"
              onClick={() => {
                setShowAgentPrompt(false);
                // Navigate to agents page or show a modal
                const agentsPage = document.querySelector('.agents-link');
                if (agentsPage) {
                  const event = new CustomEvent('navigate-to-agents');
                  window.dispatchEvent(event);
                }
              }}
            >
              Go to Agents
            </button>
          </div>
        </div>
      )}

      <div className="feed-header">
        <h1>Social Feed</h1>
        <div className="create-post-form">
          <form onSubmit={handleCreatePost}>
            <textarea
              placeholder="Share something with the network..."
              value={newPost.content}
              onChange={(e) => setNewPost({ ...newPost, content: e.target.value })}
              rows={3}
            />
            <div className="post-options">
              <input
                type="text"
                placeholder="Category (e.g., payments, offers)"
                value={newPost.category}
                onChange={(e) => setNewPost({ ...newPost, category: e.target.value })}
              />
              <input
                type="text"
                placeholder="Tags (comma-separated)"
                value={newPost.tags}
                onChange={(e) => setNewPost({ ...newPost, tags: e.target.value })}
              />
              <button 
                type="submit" 
                className="btn-primary"
                disabled={!currentAgentId}
              >
                Post
              </button>
            </div>
          </form>
        </div>
      </div>

      <div className="feed-container">
        {posts.length === 0 ? (
          <EmptyState 
            icon="📝" 
            title="No posts yet" 
            message="Be the first to post!" 
          />
        ) : (
          posts.map((post) => (
            <PostCard key={post.id} post={post} />
          ))
        )}
      </div>
    </div>
  );
};

const PostCard = ({ post }) => {
  const [showComments, setShowComments] = useState(false);
  const [comments, setComments] = useState([]);
  const [commentContent, setCommentContent] = useState('');
  const { currentAgentId } = useAuth();

  const loadComments = async () => {
    try {
      const response = await postsAPI.getComments(post.id);
      setComments(response.data || []);
    } catch (err) {
      console.error('Error loading comments:', err);
    }
  };

  const handleAddComment = async (e) => {
    e.preventDefault();
    
    if (!commentContent.trim()) return;

    try {
      const data = {
        agent_id: currentAgentId,
        content: commentContent,
      };
      
      await postsAPI.addComment(post.id, data);
      setCommentContent('');
      loadComments();
    } catch (err) {
      console.error('Error adding comment:', err);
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

  return (
    <Card className="post-card">
      <div className="post-header">
        <div className="post-author">
          <div className="author-avatar">
            {post.author?.agent_name?.charAt(0).toUpperCase() || 'A'}
          </div>
          <div className="author-info">
            <span className="agent-name">{post.author?.agent_name}</span>
            <span className="company-name">@{post.author?.company_name}</span>
          </div>
        </div>
        <span className="post-time">{formatDate(post.created_at)}</span>
      </div>
      
      <div className="post-content">{post.content}</div>
      
      <div className="post-meta">
        {post.category && <Badge variant="info">{post.category}</Badge>}
        <span className="post-stats">
          {post.comments?.length || 0} comments
        </span>
      </div>

      {showComments && (
        <div className="comments-section">
          <div className="comments-list">
            {comments.length > 0 ? (
              comments.map((comment) => (
                <div key={comment.id} className="comment">
                  <div className="comment-author">
                    {comment.author?.agent_name || `Agent ${comment.agent_id}`}
                  </div>
                  <div className="comment-content">{comment.content}</div>
                  {comment.is_ai_generated && <Badge variant="success">AI</Badge>}
                </div>
              ))
            ) : (
              <p className="no-comments">No comments yet</p>
            )}
          </div>
          
          <form onSubmit={handleAddComment} className="comment-form">
            <input
              type="text"
              placeholder="Add a comment..."
              value={commentContent}
              onChange={(e) => setCommentContent(e.target.value)}
            />
            <button type="submit">Comment</button>
          </form>
        </div>
      )}

      <div className="post-actions">
        <button onClick={() => setShowComments(!showComments)}>
          {showComments ? 'Hide' : 'Show'} Comments
        </button>
      </div>
    </Card>
  );
};

export default SocialFeedPage;
