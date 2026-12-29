import { useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, Legend } from 'recharts';

const riskEntities = [
  { id: 'BIN-003', category: 'general', label: 'Banjara Hills #4', score: 91, trend: '+5', zone: 'Zone B', factors: { fill_rate: 22.1, temperature: 11.8, pop_density: 15.2, collection_freq: 8.9, weather: 3.4, time_since: 6.5 }},
  { id: 'BIN-001', category: 'general', label: 'Jubilee Hills #1', score: 78, trend: '+3', zone: 'Zone A', factors: { fill_rate: 18.2, temperature: 14.1, pop_density: 12.3, collection_freq: 9.7, weather: -2.1, time_since: 7.4 }},
  { id: 'BIN-005', category: 'hazardous', label: 'KBR Park Gate', score: 72, trend: '+8', zone: 'Zone B', factors: { fill_rate: 16.8, temperature: 10.4, pop_density: 11.5, collection_freq: 6.2, weather: 2.1, time_since: -0.8 }},
  { id: 'BIN-007', category: 'recyclable', label: 'Gachibowli Circle', score: 48, trend: '-3', zone: 'Zone C', factors: { fill_rate: 14.5, temperature: 8.2, pop_density: 6.3, collection_freq: 10.1, weather: -1.5, time_since: 4.8 }},
  { id: 'BIN-002', category: 'recyclable', label: 'Road No. 36', score: 38, trend: '+1', zone: 'Zone A', factors: { fill_rate: 8.2, temperature: 6.4, pop_density: 7.2, collection_freq: 3.1, weather: -2.5, time_since: 3.1 }},
];

const actionData = [
  { action: 'Emergency Dispatch', confidence: 92, severity: 'critical', bins: 2, recommendation: 'Dispatch compactor CV-12 to Banjara Hills Zone B immediately. BIN-003 and BIN-005 exceed 85% fill.' },
  { action: 'Increase Collection Freq.', confidence: 78, severity: 'high', bins: 3, recommendation: 'Adjust Zone A schedule from 2×/day to 3×/day. Trending 25% above baseline fill rates this week.' },
  { action: 'Redistribute Bins', confidence: 68, severity: 'medium', bins: 4, recommendation: 'Deploy 2 additional bins near Jubilee Hills market. Current bins reaching capacity 4 hours before next collection.' },
];

const anomalies = [
  { id: 'ANOM-001', score: 0.94, desc: 'Unusual overnight fill spike at BIN-003 — possible illegal dumping event', time: '3 min ago', features: ['fill_delta: 42%/hr', 'time: 02:30 IST'] },
  { id: 'ANOM-002', score: 0.87, desc: 'Sensor malfunction suspected at BIN-007 — erratic readings for 4 hours', time: '18 min ago', features: ['variance: 8.4×', 'duration: 4hr'] },
];

const wasteDistribution = [
  { name: 'Organic', value: 42, color: '#22c55e' },
  { name: 'Recyclable', value: 28, color: '#3b82f6' },
  { name: 'General', value: 18, color: '#f59e0b' },
  { name: 'Hazardous', value: 7, color: '#ef4444' },
  { name: 'E-Waste', value: 5, color: '#a855f7' },
];

export default function DecisionBoard() {
  const [selectedEntity, setSelectedEntity] = useState(riskEntities[0]);
  const [hoveredEntity, setHoveredEntity] = useState(null);

  const getRiskColor = (s) => s >= 80 ? 'var(--fill-critical)' : s >= 60 ? 'var(--fill-high)' : s >= 30 ? 'var(--fill-medium)' : 'var(--fill-low)';
  const getRiskTag = (s) => s >= 80 ? 'critical' : s >= 60 ? 'high' : s >= 30 ? 'medium' : 'low';

  const factorData = selectedEntity ? Object.entries(selectedEntity.factors).map(([k, v]) => ({
    feature: k.replace(/_/g, ' '),
    value: v,
    fill: v >= 0 ? 'positive' : 'negative',
  })).sort((a, b) => Math.abs(b.value) - Math.abs(a.value)) : [];

  const maxFactor = Math.max(...factorData.map(d => Math.abs(d.value)), 1);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <div className="data-grid grid-4">
        {[
          { label: 'Total Bins', value: '247', color: 'accent' },
          { label: 'Overflow Risk', value: '12', color: 'danger', change: '+3 ↑' },
          { label: 'Pending Actions', value: '3', color: 'warning' },
          { label: 'Anomalies', value: '2', color: 'danger', pulse: true },
        ].map((s, i) => (
          <div key={i} className="stat-card animate-fade-in-up" style={{ animationDelay: `${i * 100}ms` }}>
            <div className="stat-label">{s.label}</div>
            <div className={`stat-value ${s.color}`}>{s.value}</div>
            {s.change && <div className="stat-change negative">{s.change}</div>}
          </div>
        ))}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
        <div className="card" style={{ padding: 0, overflow: 'hidden' }}>
          <div style={{ padding: '14px 18px', borderBottom: '1px solid var(--border-primary)' }}>
            <div className="card-title"><span className="icon">📊</span> Overflow Risk Rankings</div>
          </div>
          <div style={{ maxHeight: '360px', overflow: 'auto' }}>
            {riskEntities.map((entity) => (
              <div key={entity.id} onClick={() => setSelectedEntity(entity)}
                onMouseEnter={() => setHoveredEntity(entity)}
                onMouseLeave={() => setHoveredEntity(null)}
                style={{
                padding: '14px 18px', borderBottom: '1px solid var(--border-primary)', cursor: 'pointer',
                background: selectedEntity?.id === entity.id ? 'rgba(16, 185, 129, 0.05)' : 'transparent',
                borderLeft: `3px solid ${getRiskColor(entity.score)}`,
                transition: 'background var(--transition-fast)'
              }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <div>
                    <div style={{ fontWeight: 700, fontSize: '13px' }}>{entity.label}</div>
                    <div style={{ fontSize: '11px', color: 'var(--text-secondary)', fontFamily: 'var(--font-mono)' }}>{entity.id} • {entity.zone} • {entity.category}</div>
                  </div>
                  <div style={{ textAlign: 'right' }}>
                    <div style={{ fontSize: '24px', fontWeight: 800, fontFamily: 'var(--font-mono)', color: getRiskColor(entity.score) }}>{entity.score}</div>
                    <div style={{ fontSize: '10px', color: entity.trend.startsWith('+') ? 'var(--accent-danger)' : 'var(--accent-success)' }}>{entity.trend}</div>
                  </div>
                </div>
                <div className="threat-bar" style={{ marginTop: '8px' }}>
                  <div className={`threat-bar-fill ${getRiskTag(entity.score)}`} style={{ width: `${entity.score}%` }} />
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <div className="card-title"><span className="icon">🔍</span> Risk Factor Decomposition</div>
            <span className={`tag tag-${getRiskTag(selectedEntity?.score || 0)}`}>{selectedEntity?.label}</span>
          </div>
          <div style={{ fontSize: '12px', color: 'var(--text-secondary)', marginBottom: '14px' }}>
            Factor contributions to overflow risk = <span style={{ fontFamily: 'var(--font-mono)', color: getRiskColor(selectedEntity?.score || 0), fontWeight: 700, fontSize: '16px' }}>{selectedEntity?.score}</span>
          </div>
          <div key={selectedEntity?.id || 'empty'}>
            {factorData.map((d, i) => (
              <div key={i} className="shap-bar animate-slide-in-right" style={{ animationDelay: `${i * 50}ms` }}>
                <span className="shap-label">{d.feature}</span>
                <div className="shap-bar-track">
                  <div className={`shap-bar-fill ${d.fill}`} style={{ width: `${(Math.abs(d.value) / maxFactor) * 100}%` }} />
                </div>
                <span className="shap-value" style={{ color: d.value >= 0 ? 'var(--accent-danger)' : 'var(--accent-primary)' }}>
                  {d.value >= 0 ? '+' : ''}{d.value.toFixed(1)}
                </span>
              </div>
            ))}
          </div>
          <div style={{ marginTop: '16px', padding: '12px', background: 'var(--bg-primary)', borderRadius: 'var(--radius-sm)', fontSize: '11px' }}>
            <div style={{ fontWeight: 600, color: 'var(--accent-warning)', marginBottom: '4px' }}>Predictive Analysis</div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '4px', color: 'var(--text-secondary)' }}>
              <span>Overflow ETA: <b style={{ color: 'var(--accent-danger)' }}>2.4 hrs</b></span>
              <span>Confidence: <b style={{ color: 'var(--accent-warning)' }}>94%</b></span>
              <span>Avg Fill Rate: <b style={{ color: 'var(--text-primary)' }}>8.2%/hr</b></span>
              <span>Last Pickup: <b style={{ color: 'var(--accent-success)' }}>6h ago</b></span>
            </div>
          </div>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
        <div className="card">
          <div className="card-header">
            <div className="card-title"><span className="icon">🎯</span> Action Recommendations</div>
          </div>
          {actionData.map((a, i) => (
            <div key={i} style={{
              padding: '14px', background: 'var(--bg-primary)', borderRadius: 'var(--radius-md)',
              marginBottom: '10px', border: '1px solid var(--border-primary)',
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                <span style={{ fontWeight: 700, fontSize: '13px' }}>{a.action}</span>
                <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
                  <span className={`tag tag-${a.severity}`}>{a.severity}</span>
                  <span style={{ fontFamily: 'var(--font-mono)', fontSize: '12px', color: 'var(--accent-primary)', fontWeight: 700 }}>{a.confidence}%</span>
                </div>
              </div>
              <div style={{ fontSize: '11px', color: 'var(--text-secondary)', lineHeight: 1.5 }}>{a.recommendation}</div>
              <div style={{ fontSize: '10px', color: 'var(--text-tertiary)', marginTop: '6px' }}>{a.bins} bins affected</div>
            </div>
          ))}
        </div>

        <div className="card">
          <div className="card-header">
            <div className="card-title"><span className="icon">⚠️</span> Anomaly Detection</div>
          </div>
          {anomalies.map((a) => (
            <div key={a.id} style={{
              padding: '14px', background: 'rgba(239, 68, 68, 0.05)', borderRadius: 'var(--radius-md)',
              marginBottom: '10px', border: '1px solid rgba(239, 68, 68, 0.2)',
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                <span style={{ fontFamily: 'var(--font-mono)', fontWeight: 700, fontSize: '12px', color: 'var(--accent-danger)' }}>{a.id}</span>
                <span style={{ fontSize: '10px', color: 'var(--text-tertiary)' }}>{a.time}</span>
              </div>
              <div style={{ fontSize: '12px', color: 'var(--text-primary)', marginBottom: '8px' }}>{a.desc}</div>
              <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap' }}>
                {a.features.map((f, i) => (
                  <span key={i} style={{ fontSize: '10px', padding: '2px 8px', background: 'var(--bg-tertiary)', borderRadius: '10px', color: 'var(--text-secondary)', fontFamily: 'var(--font-mono)' }}>{f}</span>
                ))}
                <span style={{ fontSize: '10px', padding: '2px 8px', background: 'rgba(239, 68, 68, 0.15)', borderRadius: '10px', color: 'var(--accent-danger)', fontWeight: 700 }}>score: {a.score}</span>
              </div>
            </div>
          ))}

          <div style={{ marginTop: '16px' }}>
            <div style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '10px' }}>Waste Composition (City-Wide)</div>
            <ResponsiveContainer width="100%" height={180}>
              <PieChart>
                <Pie data={wasteDistribution} cx="50%" cy="50%" innerRadius={45} outerRadius={75} paddingAngle={3} dataKey="value">
                  {wasteDistribution.map((entry, i) => (
                    <Cell key={i} fill={entry.color} opacity={(!hoveredEntity || entry.name.toLowerCase().includes(hoveredEntity?.category)) ? 1 : 0.3} style={{ transition: 'opacity 0.3s' }} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ background: 'var(--bg-elevated)', border: '1px solid var(--border-primary)', borderRadius: '8px', fontSize: '12px' }} />
              </PieChart>
            </ResponsiveContainer>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', justifyContent: 'center' }}>
              {wasteDistribution.map((d, i) => (
                <div key={i} style={{ display: 'flex', alignItems: 'center', gap: '4px', fontSize: '10px', color: 'var(--text-secondary)' }}>
                  <span style={{ width: 8, height: 8, borderRadius: '50%', background: d.color }} />{d.name}
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
