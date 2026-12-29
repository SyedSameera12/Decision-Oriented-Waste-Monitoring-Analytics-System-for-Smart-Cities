import { useEffect } from 'react';
import { Outlet, useNavigate, useLocation } from 'react-router-dom';
import useAppStore from '../store/appStore';

const navItems = [
  { section: 'Monitoring', items: [
    { path: '/map', icon: '🗺️', label: 'City Waste Map', id: 'nav-map' },
    { path: '/decisions', icon: '📊', label: 'Decision Board', id: 'nav-decisions', badge: true },
  ]},
  { section: 'Analysis', items: [
    { path: '/analytics', icon: '📈', label: 'Waste Analytics', id: 'nav-analytics' },
    { path: '/fusion', icon: '🔗', label: 'Data Fusion', id: 'nav-fusion' },
  ]},
  { section: 'System', items: [
    { path: '/models', icon: '🤖', label: 'AI Models', id: 'nav-models' },
    { path: '/reports', icon: '📋', label: 'Municipal Reports', id: 'nav-reports' },
  ]},
];

export default function DashboardLayout() {
  const navigate = useNavigate();
  const location = useLocation();
  const { unacknowledgedCount, sensors, isSimulating, toggleSimulation, simulateTick } = useAppStore();
  const activeSensors = sensors.filter(s => s.status === 'active').length;

  useEffect(() => {
    let interval;
    if (isSimulating) {
      interval = setInterval(() => {
        simulateTick();
      }, 1000);
    }
    return () => clearInterval(interval);
  }, [isSimulating, simulateTick]);

  const formatTime = () => {
    const d = new Date();
    return d.toISOString().replace('T', ' ').substring(0, 19) + ' IST';
  };

  const sensorIcons = { ultrasonic: '📡', weight: '⚖️', camera: '📹', gps: '📍', environmental: '🌡️' };

  return (
    <div className="app-layout">
      {/* Sidebar */}
      <aside className="sidebar">
        <div className="sidebar-header">
          <div className="sidebar-logo">♻️</div>
          <div>
            <div className="sidebar-title">SENTINEL</div>
            <div className="sidebar-subtitle">Smart Waste Intelligence</div>
          </div>
        </div>

        <nav className="sidebar-nav">
          {navItems.map((section) => (
            <div key={section.section}>
              <div className="nav-section-label">{section.section}</div>
              {section.items.map((item) => (
                <div
                  key={item.path}
                  id={item.id}
                  className={`nav-item ${location.pathname === item.path ? 'active' : ''}`}
                  onClick={() => navigate(item.path)}
                >
                  <span className="nav-icon">{item.icon}</span>
                  <span>{item.label}</span>
                  {item.badge && unacknowledgedCount > 0 && (
                    <span className="nav-badge">{unacknowledgedCount}</span>
                  )}
                </div>
              ))}
            </div>
          ))}
        </nav>

        {/* IoT Sensor Status Footer */}
        <div style={{
          padding: '14px 16px',
          borderTop: '1px solid var(--border-primary)',
          fontSize: '11px',
        }}>
          <div style={{ color: 'var(--text-tertiary)', marginBottom: '8px', fontWeight: 600, letterSpacing: '1px', textTransform: 'uppercase' }}>
            IoT Network
          </div>
          {sensors.map((s) => (
            <div key={s.id} style={{
              display: 'flex', alignItems: 'center', gap: '8px',
              padding: '3px 0', color: 'var(--text-secondary)',
            }}>
              <span style={{
                width: 6, height: 6, borderRadius: '50%',
                background: s.status === 'active' ? 'var(--accent-success)' : 'var(--text-tertiary)',
                boxShadow: s.status === 'active' ? '0 0 6px var(--accent-success)' : 'none',
                flexShrink: 0,
              }} />
              <span style={{ flex: 1 }}>{sensorIcons[s.type] || '📡'} {s.name}</span>
              <span style={{ fontFamily: 'var(--font-mono)', fontSize: '10px', color: 'var(--text-tertiary)' }}>
                {s.range}
              </span>
            </div>
          ))}
          <div style={{ marginTop: '8px', color: 'var(--accent-primary)', fontWeight: 600 }}>
            {activeSensors}/{sensors.length} Online
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <div className="main-content">
        <header className="top-bar">
          <div className="top-bar-title">
            {navItems.flatMap(s => s.items).find(i => i.path === location.pathname)?.label || 'SENTINEL WMS'}
          </div>

          <div className="status-indicator">
            <span className="status-dot" />
            <span>Network Online</span>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
            <button 
              className={`btn btn-sm ${isSimulating ? 'btn-danger' : 'btn-primary'}`} 
              onClick={toggleSimulation}
              title="Toggle Live Collection Simulation"
            >
              {isSimulating ? '🛑 Stop Simulation' : '▶️ Simulate Collection'}
            </button>
            <div className="status-indicator">
              <span style={{ fontFamily: 'var(--font-mono)', fontSize: '11px', color: 'var(--accent-primary)' }}>
                {formatTime()}
              </span>
            </div>
            <div style={{
              display: 'flex', alignItems: 'center', gap: '6px',
              padding: '4px 12px', borderRadius: 'var(--radius-sm)',
              background: 'rgba(16, 185, 129, 0.1)', border: '1px solid rgba(16, 185, 129, 0.2)',
              fontSize: '11px', fontWeight: 600, color: 'var(--accent-success)',
            }}>
              ● SMART CITY READY
            </div>
          </div>
        </header>

        <div className="content-area">
          <Outlet />
        </div>
      </div>
    </div>
  );
}
