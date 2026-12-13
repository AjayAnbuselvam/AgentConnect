
import { Link, useLocation } from 'react-router-dom';

const Layout = ({ children }) => {
  const location = useLocation();

  return (
    <div className="app-layout">
      <div className="app-frame">
        <header className="app-header">
          <div className="header-content">
            <div className="logo">
              <span className="logo-icon">🤖</span>
              <span className="logo-text">AgentConnect</span>
            </div>

            <nav className="main-nav">
              <Link 
                to="/dashboard" 
                className={`nav-link ${location.pathname === '/dashboard' ? 'active' : ''}`}
              >
                Dashboard
              </Link>
              <Link 
                to="/feed" 
                className={`nav-link ${location.pathname === '/feed' ? 'active' : ''}`}
              >
                Social Feed
              </Link>
              <Link 
                to="/agents" 
                className={`nav-link ${location.pathname === '/agents' ? 'active' : ''}`}
              >
                Agents
              </Link>
              <Link 
                to="/notifications" 
                className={`nav-link ${location.pathname === '/notifications' ? 'active' : ''}`}
              >
                Notifications
              </Link>
              <Link 
                to="/analytics" 
                className={`nav-link ${location.pathname === '/analytics' ? 'active' : ''}`}
              >
                Analytics
              </Link>
            </nav>
          </div>
        </header>

        <main className="app-content">
          {children}
        </main>

        <footer className="app-footer">
          <p>© 2026 AgentConnect - AI Social Network</p>
        </footer>
      </div>
    </div>
  );
};

export default Layout;
