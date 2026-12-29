import { useState } from 'react';
import toast from 'react-hot-toast';
import useAppStore from '../store/appStore';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, BarChart, Bar } from 'recharts';

const fillTrendData = Array.from({ length: 24 }, (_, i) => ({
  hour: `${String(i).padStart(2, '0')}:00`,
  'Zone A': 20 + Math.sin(i / 4) * 30 + Math.random() * 10 + (i > 8 && i < 20 ? 15 : 0),
  'Zone B': 25 + Math.cos(i / 3) * 25 + Math.random() * 10 + (i > 10 && i < 18 ? 20 : 0),
  'Zone C': 15 + Math.sin(i / 5) * 20 + Math.random() * 8,
  'Zone D': 30 + Math.cos(i / 4) * 20 + Math.random() * 12,
}));

const wasteCompositionByZone = [
  { zone: 'Zone A', organic: 45, recyclable: 30, general: 15, hazardous: 8, ewaste: 2 },
  { zone: 'Zone B', organic: 38, recyclable: 25, general: 22, hazardous: 10, ewaste: 5 },
  { zone: 'Zone C', organic: 52, recyclable: 28, general: 12, hazardous: 5, ewaste: 3 },
  { zone: 'Zone D', organic: 40, recyclable: 35, general: 14, hazardous: 6, ewaste: 5 },
];

const collectionLog = [
  { id: 'COL-001', truck: 'CV-12', zone: 'Zone A', bins: 12, weight: '3.4 tons', time: '06:15 IST', duration: '45 min', status: 'completed' },
  { id: 'COL-002', truck: 'MT-07', zone: 'Zone B', bins: 8, weight: '1.8 tons', time: '07:30 IST', duration: '32 min', status: 'completed' },
  { id: 'COL-003', truck: 'CV-19', zone: 'Zone D', bins: 15, weight: '4.1 tons', time: '08:00 IST', duration: '55 min', status: 'completed' },
  { id: 'COL-004', truck: 'CV-12', zone: 'Zone A', bins: 10, weight: '2.9 tons', time: '14:00 IST', duration: '40 min', status: 'in_progress' },
  { id: 'COL-005', truck: 'MT-07', zone: 'Zone C', bins: 6, weight: '-', time: '14:30 IST', duration: '-', status: 'scheduled' },
];

const zoneMetrics = [
  { zone: 'Zone A', bins: 45, avgFill: 62, collections: 3, compliance: 94, recyclingRate: 34 },
  { zone: 'Zone B', bins: 38, avgFill: 71, collections: 2, compliance: 87, recyclingRate: 28 },
  { zone: 'Zone C', bins: 52, avgFill: 41, collections: 2, compliance: 96, recyclingRate: 38 },
  { zone: 'Zone D', bins: 34, avgFill: 55, collections: 3, compliance: 91, recyclingRate: 42 },
];

export default function WasteAnalytics() {
  const [tab, setTab] = useState('trends');
  const { changeEvents, addChangeEvent } = useAppStore();

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <div className="tabs" style={{ alignSelf: 'flex-start' }}>
        {[
          { id: 'trends', label: '📈 Fill Level Trends' },
          { id: 'zones', label: '🏘️ Zone Comparison' },
          { id: 'composition', label: '♻️ Waste Composition' },
          { id: 'collection', label: '🚛 Collection Log' },
          { id: 'detection', label: '🔄 Trend Detection' },
        ].map(t => (
          <button key={t.id} className={`tab ${tab === t.id ? 'active' : ''}`} onClick={() => setTab(t.id)}>{t.label}</button>
        ))}
      </div>

      {tab === 'trends' && (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 300px', gap: '16px' }}>
          <div className="card">
            <div className="card-title" style={{ marginBottom: '16px' }}><span className="icon">📈</span> 24-Hour Fill Level Trends by Zone</div>
            <ResponsiveContainer width="100%" height={380}>
              <LineChart data={fillTrendData}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
                <XAxis dataKey="hour" stroke="var(--text-tertiary)" fontSize={11} />
                <YAxis stroke="var(--text-tertiary)" fontSize={11} unit="%" />
                <Tooltip contentStyle={{ background: 'var(--bg-elevated)', border: '1px solid var(--border-primary)', borderRadius: '8px', fontSize: '12px' }} />
                <Legend />
                <Line type="monotone" dataKey="Zone A" stroke="#10b981" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="Zone B" stroke="#f97316" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="Zone C" stroke="#3b82f6" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="Zone D" stroke="#a855f7" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
          <div className="card">
            <div className="card-title" style={{ marginBottom: '16px' }}><span className="icon">📊</span> Zone Summary</div>
            {zoneMetrics.map((z, i) => (
              <div key={i} style={{ padding: '10px 0', borderBottom: i < zoneMetrics.length - 1 ? '1px solid var(--border-primary)' : 'none' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                  <span style={{ fontSize: '13px', fontWeight: 600 }}>{z.zone}</span>
                  <span style={{ fontFamily: 'var(--font-mono)', fontWeight: 700, color: z.avgFill >= 70 ? 'var(--accent-danger)' : z.avgFill >= 50 ? 'var(--accent-warning)' : 'var(--accent-success)' }}>{z.avgFill}%</span>
                </div>
                <div className="threat-bar">
                  <div style={{ height: '100%', width: `${z.avgFill}%`, borderRadius: '3px', background: z.avgFill >= 70 ? '#f97316' : z.avgFill >= 50 ? '#f59e0b' : '#22c55e', transition: 'width 0.5s' }} />
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '10px', color: 'var(--text-tertiary)', marginTop: '4px' }}>
                  <span>{z.bins} bins</span>
                  <span>{z.collections}×/day</span>
                  <span>♻️ {z.recyclingRate}%</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === 'zones' && (
        <div className="card">
          <div className="card-title" style={{ marginBottom: '16px' }}><span className="icon">🏘️</span> Zone Performance Comparison</div>
          <table className="data-table">
            <thead><tr><th>Zone</th><th>Bins</th><th>Avg Fill</th><th>Daily Collections</th><th>Compliance</th><th>Recycling Rate</th><th>Status</th></tr></thead>
            <tbody>
              {zoneMetrics.map((z, i) => (
                <tr key={i}>
                  <td style={{ fontWeight: 700 }}>{z.zone}</td>
                  <td style={{ fontFamily: 'var(--font-mono)' }}>{z.bins}</td>
                  <td><span style={{ fontFamily: 'var(--font-mono)', color: z.avgFill >= 70 ? 'var(--accent-danger)' : 'var(--text-primary)' }}>{z.avgFill}%</span></td>
                  <td style={{ fontFamily: 'var(--font-mono)' }}>{z.collections}×</td>
                  <td><span style={{ fontFamily: 'var(--font-mono)', color: z.compliance >= 90 ? 'var(--accent-success)' : 'var(--accent-warning)' }}>{z.compliance}%</span></td>
                  <td><span style={{ fontFamily: 'var(--font-mono)', color: z.recyclingRate >= 35 ? 'var(--accent-success)' : 'var(--text-secondary)' }}>{z.recyclingRate}%</span></td>
                  <td><span className={`tag ${z.avgFill >= 70 ? 'tag-high' : z.avgFill >= 50 ? 'tag-medium' : 'tag-low'}`}>{z.avgFill >= 70 ? 'At Risk' : z.avgFill >= 50 ? 'Moderate' : 'Healthy'}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === 'composition' && (
        <div className="card">
          <div className="card-title" style={{ marginBottom: '16px' }}><span className="icon">♻️</span> Waste Composition by Zone</div>
          <ResponsiveContainer width="100%" height={350}>
            <BarChart data={wasteCompositionByZone}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
              <XAxis dataKey="zone" stroke="var(--text-tertiary)" fontSize={11} />
              <YAxis stroke="var(--text-tertiary)" fontSize={11} unit="%" />
              <Tooltip contentStyle={{ background: 'var(--bg-elevated)', border: '1px solid var(--border-primary)', borderRadius: '8px', fontSize: '12px' }} />
              <Legend />
              <Bar dataKey="organic" stackId="a" fill="#22c55e" name="Organic" />
              <Bar dataKey="recyclable" stackId="a" fill="#3b82f6" name="Recyclable" />
              <Bar dataKey="general" stackId="a" fill="#f59e0b" name="General" />
              <Bar dataKey="hazardous" stackId="a" fill="#ef4444" name="Hazardous" />
              <Bar dataKey="ewaste" stackId="a" fill="#a855f7" name="E-Waste" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}

      {tab === 'collection' && (
        <div className="card">
          <div className="card-header">
            <div className="card-title"><span className="icon">🚛</span> Collection Activity Log</div>
            <button className="btn btn-sm btn-primary" onClick={() => toast.success('Collection data exported as CSV')}>Export CSV</button>
          </div>
          <table className="data-table">
            <thead><tr><th>ID</th><th>Truck</th><th>Zone</th><th>Bins</th><th>Weight</th><th>Time</th><th>Duration</th><th>Status</th></tr></thead>
            <tbody>
              {collectionLog.map(c => (
                <tr key={c.id}>
                  <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 600 }}>{c.id}</td>
                  <td>{c.truck}</td>
                  <td>{c.zone}</td>
                  <td style={{ fontFamily: 'var(--font-mono)' }}>{c.bins}</td>
                  <td style={{ fontFamily: 'var(--font-mono)' }}>{c.weight}</td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontSize: '12px' }}>{c.time}</td>
                  <td style={{ fontFamily: 'var(--font-mono)' }}>{c.duration}</td>
                  <td><span className={`tag ${c.status === 'completed' ? 'tag-low' : c.status === 'in_progress' ? 'tag-info' : 'tag-medium'}`}>{c.status.replace(/_/g, ' ')}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === 'detection' && (
        <div className="card">
          <div className="card-header">
            <div className="card-title"><span className="icon">🔄</span> Trend Detection Events</div>
            <button className="btn btn-primary btn-sm" onClick={() => {
              const tid = toast.loading('Running trend analysis on latest sensor data...');
              setTimeout(() => {
                const newId = `TRD-${String(changeEvents.length + 1).padStart(3, '0')}`;
                addChangeEvent({
                  id: newId, type: 'fill_spike', magnitude: 0.94, severity: 'critical',
                  desc: 'Major fill rate anomaly — 3 bins in Zone B showing 40%+ fill increase in 2 hours.',
                  time: 'Just now'
                });
                toast.success(`Trend detected. Event ${newId} logged.`, { id: tid });
              }, 2500);
            }}>Run Analysis</button>
          </div>
          {changeEvents.map(e => (
            <div key={e.id} style={{
              padding: '14px', background: 'var(--bg-primary)', borderRadius: 'var(--radius-md)', marginBottom: '10px',
              border: `1px solid ${e.severity === 'high' || e.severity === 'critical' ? 'rgba(249, 115, 22, 0.3)' : 'var(--border-primary)'}`,
              borderLeft: `3px solid ${e.severity === 'critical' ? 'var(--fill-critical)' : e.severity === 'high' ? 'var(--fill-high)' : 'var(--fill-medium)'}`,
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
                  <span style={{ fontFamily: 'var(--font-mono)', fontWeight: 700, fontSize: '12px' }}>{e.id}</span>
                  <span className={`tag tag-${e.severity}`}>{e.type.replace(/_/g, ' ')}</span>
                </div>
                <span style={{ fontSize: '10px', color: 'var(--text-tertiary)' }}>{e.time}</span>
              </div>
              <div style={{ fontSize: '12px', color: 'var(--text-primary)', marginBottom: '6px' }}>{e.desc}</div>
              <div style={{ display: 'flex', gap: '12px', fontSize: '11px', color: 'var(--text-tertiary)' }}>
                <span>Magnitude: <b style={{ color: 'var(--accent-warning)' }}>{e.magnitude}</b></span>
                <button className="btn btn-sm btn-secondary" onClick={() => { setTab('trends'); toast.success(`Loaded trend data for ${e.id}`); }}>View Trend</button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
