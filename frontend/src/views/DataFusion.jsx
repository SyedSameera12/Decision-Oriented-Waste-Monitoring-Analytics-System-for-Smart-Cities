import { useState } from 'react';
import toast from 'react-hot-toast';
import useAppStore from '../store/appStore';
import { RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend } from 'recharts';

const algorithms = [
  { id: 'iot_cctv', name: 'IoT + CCTV Fusion', desc: 'Combines ultrasonic fill data with CCTV visual confirmation', modalities: 'Ultrasonic + Camera', quality: 94 },
  { id: 'multi_sensor', name: 'Multi-Sensor Consensus', desc: 'Weighted voting across ultrasonic, weight, and environmental sensors', modalities: 'Multi-sensor', quality: 89 },
  { id: 'gps_schedule', name: 'GPS + Schedule', desc: 'Correlates truck GPS data with collection schedule compliance', modalities: 'GPS + Calendar', quality: 85 },
  { id: 'weather_corr', name: 'Weather Correlation', desc: 'Adjusts fill predictions based on weather and seasonal patterns', modalities: 'IoT + Weather API', quality: 82 },
  { id: 'deep_fusion', name: 'Deep Sensor Fusion', desc: 'Transformer-based multi-modal fusion for anomaly detection', modalities: 'All sensors', quality: 96 },
];

const qualityRadar = [
  { metric: 'Accuracy', iot_cctv: 94, multi_sensor: 89, deep_fusion: 96 },
  { metric: 'Latency', iot_cctv: 88, multi_sensor: 92, deep_fusion: 78 },
  { metric: 'Coverage', iot_cctv: 82, multi_sensor: 95, deep_fusion: 90 },
  { metric: 'Reliability', iot_cctv: 91, multi_sensor: 85, deep_fusion: 93 },
  { metric: 'Completeness', iot_cctv: 87, multi_sensor: 80, deep_fusion: 95 },
  { metric: 'Freshness', iot_cctv: 90, multi_sensor: 88, deep_fusion: 85 },
];

const timelineData = Array.from({ length: 12 }, (_, i) => ({
  time: `${String(i * 2).padStart(2, '0')}:00`,
  accuracy: 88 + Math.random() * 8,
  coverage: 78 + Math.random() * 15,
  latency: 120 + Math.random() * 80,
  freshness: 90 + Math.random() * 8,
}));

export default function DataFusion() {
  const [selected, setSelected] = useState('iot_cctv');
  const [params, setParams] = useState({ confidence_threshold: 0.85, window_size: 60, fusion_rule: 'weighted_avg' });
  const [tab, setTab] = useState('config');
  const { fusionSessions, addFusionSession, updateSessionStatus } = useAppStore();

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <div className="tabs" style={{ alignSelf: 'flex-start' }}>
        {['config', 'quality', 'compare'].map(t => (
          <button key={t} className={`tab ${tab === t ? 'active' : ''}`} onClick={() => setTab(t)}>
            {t === 'config' ? '⚙️ Pipeline Config' : t === 'quality' ? '📊 Quality Metrics' : '🔬 Algorithm Compare'}
          </button>
        ))}
      </div>

      {tab === 'config' && (
        <div style={{ display: 'grid', gridTemplateColumns: '360px 1fr', gap: '16px' }}>
          <div className="card" style={{ padding: 0, overflow: 'hidden' }}>
            <div style={{ padding: '14px 18px', borderBottom: '1px solid var(--border-primary)' }}>
              <div className="card-title"><span className="icon">🔗</span> Fusion Algorithms</div>
            </div>
            {algorithms.map(a => (
              <div key={a.id} onClick={() => setSelected(a.id)} style={{
                padding: '14px 18px', borderBottom: '1px solid var(--border-primary)', cursor: 'pointer',
                background: selected === a.id ? 'rgba(16, 185, 129, 0.06)' : 'transparent',
                borderLeft: `3px solid ${selected === a.id ? 'var(--accent-primary)' : 'transparent'}`,
              }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span style={{ fontWeight: 700, fontSize: '13px' }}>{a.name}</span>
                  <span className="tag tag-accent">{a.quality}%</span>
                </div>
                <div style={{ fontSize: '11px', color: 'var(--text-secondary)', marginTop: '4px' }}>{a.desc}</div>
                <div style={{ fontSize: '10px', color: 'var(--text-tertiary)', marginTop: '4px', fontFamily: 'var(--font-mono)' }}>{a.modalities}</div>
              </div>
            ))}
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            <div className="card">
              <div className="card-header">
                <div className="card-title"><span className="icon">⚙️</span> {algorithms.find(a => a.id === selected)?.name} Parameters</div>
                <button className="btn btn-primary btn-sm" onClick={() => {
                  const tid = toast.loading('Running data fusion pipeline...');
                  const methodName = algorithms.find(a => a.id === selected)?.name || 'Unknown';
                  const newSession = { id: `FSN-00${fusionSessions.length + 1}`, method: methodName, status: 'processing', quality: '-', time: '...' };
                  addFusionSession(newSession);
                  setTimeout(() => {
                    updateSessionStatus(newSession.id, { status: 'completed', quality: 90 + Math.floor(Math.random() * 8), time: `${(1 + Math.random() * 2).toFixed(1)}s` });
                    toast.success('Data fusion completed!', { id: tid });
                  }, 2500);
                }}>Run Fusion</button>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
                <div>
                  <label style={{ fontSize: '11px', color: 'var(--text-secondary)', fontWeight: 600, display: 'block', marginBottom: '6px' }}>Confidence Threshold</label>
                  <input type="range" min={50} max={99} value={params.confidence_threshold * 100} onChange={e => setParams({ ...params, confidence_threshold: +e.target.value / 100 })}
                    style={{ width: '100%', accentColor: 'var(--accent-primary)' }} />
                  <div style={{ fontSize: '12px', fontFamily: 'var(--font-mono)', color: 'var(--accent-primary)', textAlign: 'center' }}>{(params.confidence_threshold * 100).toFixed(0)}%</div>
                </div>
                <div>
                  <label style={{ fontSize: '11px', color: 'var(--text-secondary)', fontWeight: 600, display: 'block', marginBottom: '6px' }}>Time Window (sec)</label>
                  <input type="range" min={10} max={300} value={params.window_size} onChange={e => setParams({ ...params, window_size: +e.target.value })}
                    style={{ width: '100%', accentColor: 'var(--accent-primary)' }} />
                  <div style={{ fontSize: '12px', fontFamily: 'var(--font-mono)', color: 'var(--accent-primary)', textAlign: 'center' }}>{params.window_size}s</div>
                </div>
                <div>
                  <label style={{ fontSize: '11px', color: 'var(--text-secondary)', fontWeight: 600, display: 'block', marginBottom: '6px' }}>Fusion Rule</label>
                  <select value={params.fusion_rule} onChange={e => setParams({ ...params, fusion_rule: e.target.value })} style={{
                    width: '100%', padding: '8px 12px', background: 'var(--bg-primary)', border: '1px solid var(--border-primary)',
                    borderRadius: 'var(--radius-sm)', color: 'var(--text-primary)', fontSize: '13px',
                  }}>
                    {['weighted_avg', 'max_confidence', 'bayesian', 'voting'].map(r => <option key={r} value={r}>{r.replace(/_/g, ' ')}</option>)}
                  </select>
                </div>
                <div>
                  <label style={{ fontSize: '11px', color: 'var(--text-secondary)', fontWeight: 600, display: 'block', marginBottom: '6px' }}>Source Sensors</label>
                  <div style={{ padding: '8px 12px', background: 'var(--bg-primary)', border: '1px solid var(--border-primary)', borderRadius: 'var(--radius-sm)', fontSize: '13px', color: 'var(--accent-primary)' }}>
                    {algorithms.find(a => a.id === selected)?.modalities}
                  </div>
                </div>
              </div>
            </div>

            <div className="card">
              <div className="card-header">
                <div className="card-title"><span className="icon">📁</span> Recent Fusion Sessions</div>
              </div>
              <table className="data-table">
                <thead><tr><th>Session</th><th>Method</th><th>Status</th><th>Quality</th><th>Time</th></tr></thead>
                <tbody>
                  {fusionSessions.map(s => (
                    <tr key={s.id}>
                      <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 600 }}>{s.id}</td>
                      <td>{s.method}</td>
                      <td><span className={`tag ${s.status === 'completed' ? 'tag-low' : 'tag-info'}`}>{s.status}</span></td>
                      <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 700, color: s.quality !== '-' && s.quality >= 85 ? 'var(--accent-success)' : 'var(--text-secondary)' }}>{s.quality}%</td>
                      <td style={{ fontFamily: 'var(--font-mono)', fontSize: '12px' }}>{s.time}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {tab === 'quality' && (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
          <div className="card">
            <div className="card-title" style={{ marginBottom: '16px' }}><span className="icon">📈</span> Quality Metrics Timeline</div>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={timelineData}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
                <XAxis dataKey="time" stroke="var(--text-tertiary)" fontSize={11} />
                <YAxis stroke="var(--text-tertiary)" fontSize={11} />
                <Tooltip contentStyle={{ background: 'var(--bg-elevated)', border: '1px solid var(--border-primary)', borderRadius: '8px', fontSize: '12px' }} />
                <Legend />
                <Line type="monotone" dataKey="accuracy" stroke="#10b981" strokeWidth={2} dot={false} name="Accuracy" />
                <Line type="monotone" dataKey="coverage" stroke="#3b82f6" strokeWidth={2} dot={false} name="Coverage" />
                <Line type="monotone" dataKey="freshness" stroke="#f59e0b" strokeWidth={2} dot={false} name="Freshness" />
              </LineChart>
            </ResponsiveContainer>
          </div>
          <div className="card">
            <div className="card-title" style={{ marginBottom: '16px' }}><span className="icon">🎯</span> Quality Radar — Current Session</div>
            <ResponsiveContainer width="100%" height={300}>
              <RadarChart data={qualityRadar}>
                <PolarGrid stroke="rgba(255,255,255,0.08)" />
                <PolarAngleAxis dataKey="metric" stroke="var(--text-secondary)" fontSize={11} />
                <PolarRadiusAxis stroke="var(--text-tertiary)" fontSize={10} />
                <Radar name="IoT+CCTV" dataKey="iot_cctv" stroke="#10b981" fill="#10b981" fillOpacity={0.15} strokeWidth={2} />
                <Radar name="Deep Fusion" dataKey="deep_fusion" stroke="#3b82f6" fill="#3b82f6" fillOpacity={0.1} strokeWidth={2} />
                <Legend />
                <Tooltip contentStyle={{ background: 'var(--bg-elevated)', border: '1px solid var(--border-primary)', borderRadius: '8px', fontSize: '12px' }} />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {tab === 'compare' && (
        <div className="card">
          <div className="card-title" style={{ marginBottom: '16px' }}><span className="icon">🔬</span> Algorithm Comparison Matrix</div>
          <table className="data-table">
            <thead><tr><th>Algorithm</th><th>Accuracy</th><th>Latency</th><th>Coverage</th><th>Reliability</th><th>Freshness</th><th>Best For</th></tr></thead>
            <tbody>
              {[
                { name: 'IoT + CCTV', a: '94%', l: '180ms', c: '82%', r: '91%', f: '90%', best: 'Fill Verify' },
                { name: 'Multi-Sensor', a: '89%', l: '120ms', c: '95%', r: '85%', f: '88%', best: 'Coverage' },
                { name: 'GPS + Schedule', a: '85%', l: '95ms', c: '78%', r: '92%', f: '94%', best: 'Compliance' },
                { name: 'Weather Corr.', a: '82%', l: '250ms', c: '70%', r: '80%', f: '85%', best: 'Prediction' },
                { name: 'Deep Fusion', a: '96%', l: '85ms*', c: '90%', r: '93%', f: '85%', best: 'Anomaly Det.' },
              ].map((r, i) => (
                <tr key={i}>
                  <td style={{ fontWeight: 700 }}>{r.name}</td>
                  <td style={{ fontFamily: 'var(--font-mono)', color: parseFloat(r.a) >= 90 ? 'var(--accent-success)' : 'var(--text-primary)' }}>{r.a}</td>
                  <td style={{ fontFamily: 'var(--font-mono)' }}>{r.l}</td>
                  <td style={{ fontFamily: 'var(--font-mono)' }}>{r.c}</td>
                  <td style={{ fontFamily: 'var(--font-mono)' }}>{r.r}</td>
                  <td style={{ fontFamily: 'var(--font-mono)' }}>{r.f}</td>
                  <td><span className="tag tag-accent">{r.best}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
          <div style={{ fontSize: '10px', color: 'var(--text-tertiary)', marginTop: '8px' }}>* GPU-accelerated inference. CPU fallback ~3× slower.</div>
        </div>
      )}
    </div>
  );
}
