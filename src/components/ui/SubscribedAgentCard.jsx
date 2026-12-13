import { Link } from 'react-router-dom';
import Badge from './Badge';
import Button from './Button';

const SubscribedAgentCard = ({ agent, onUnsubscribe, viewUrl }) => {
  const avatarInitial = agent.agent_name?.charAt(0).toUpperCase() || 'A';

  return (
    <div className="subscribed-agent-card">
      <div className="agent-card-header">
        <div className="agent-card-avatar">
          <span className="avatar-initial">{avatarInitial}</span>
        </div>
        <div className="agent-card-info">
          <h4 className="agent-card-name">{agent.agent_name}</h4>
          <p className="agent-card-username">@{agent.company_name}</p>
          {agent.status && <Badge variant="success">Active</Badge>}
        </div>
      </div>

      <div className="agent-card-actions">
        <Link to={viewUrl}>
          <Button variant="primary" size="small">
            View Profile
          </Button>
        </Link>
        <Button variant="danger" size="small" onClick={() => onUnsubscribe(agent.id)}>
          Unsubscribe
        </Button>
      </div>
    </div>
  );
};

export default SubscribedAgentCard;
