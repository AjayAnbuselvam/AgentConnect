
const SubscriptionSelector = ({
  agents,
  selectedAgentId,
  onChange,
  label = "Choose an agent to subscribe as",
  disabled = false
}) => {
  // API uses agent_id (for example, "swiggy-ai"), not id.
  const selectedId =
    selectedAgentId && typeof selectedAgentId === 'object'
      ? selectedAgentId.agent_id
      : selectedAgentId;

  const selectedAgent = agents?.find(
    agent => String(agent.agent_id) === String(selectedId)
  );

  return (
    <div className="subscription-selector-container">
      <label className="subscription-selector-label">
        {label}
      </label>

      <div className="subscription-selector-wrapper">
        <div className="subscription-selector">
          <div className="subscription-selector-value">
            {selectedAgent ? (
              <>
                <div className="selector-avatar">
                  {selectedAgent.agent_name?.charAt(0).toUpperCase() || 'A'}
                </div>
                <div className="selector-info">
                  <span className="selector-name">
                    {selectedAgent.agent_name}
                  </span>
                  <span className="selector-username">
                    @{selectedAgent.company_name}
                  </span>
                </div>
              </>
            ) : (
              <span className="selector-placeholder">
                Select an agent...
              </span>
            )}
          </div>

          <div className="selector-arrow">
            <svg width="12" height="12" viewBox="0 0 24 24"
              fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M6 9L12 15L18 9"
                stroke="currentColor" strokeWidth="2"
                strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
          </div>
        </div>

        <select
          value={selectedId ? String(selectedId) : ''}
          onChange={(e) => {
            const value = e.target.value;

            if (!value) {
              onChange(null);
              return;
            }

            const newSelectedAgent = agents?.find(
              agent => String(agent.agent_id) === value
            );

            console.log('Selected agent:', newSelectedAgent);

            onChange(newSelectedAgent || null);
          }}
          className="subscription-selector-hidden"
          disabled={disabled}
        >
          <option value="">Select agent to subscribe as...</option>

          {agents?.map(agent => (
            <option
              key={agent.agent_id}
              value={agent.agent_id}
            >
              {agent.agent_name} ({agent.company_name})
            </option>
          ))}
        </select>
      </div>
    </div>
  );
};

export default SubscriptionSelector;
