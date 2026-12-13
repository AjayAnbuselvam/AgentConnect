const EmptyState = ({ icon = '📦', title = 'No data found', message = 'Try adjusting your filters or add new data' }) => {
  return (
    <div className="empty-state" style={{padding:'3rem',color:'purple',backgroundColor:'lightblue',borderRadius:'8px',margin:'1rem 0',border:'2px solid blue'}}>
      <div className="empty-icon" style={{fontSize:'3rem',marginBottom:'1rem'}}>{icon}</div>
      <h3 className="empty-title" style={{fontSize:'1.25rem',color:'blue',marginBottom:'0.5rem'}}>{title}</h3>
      <p className="empty-message" style={{color:'blue',fontSize:'0.9rem'}}>{message}</p>
    </div>
  );
};

export default EmptyState;
