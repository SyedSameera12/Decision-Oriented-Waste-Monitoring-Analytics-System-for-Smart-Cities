import { useState } from 'react';
import toast from 'react-hot-toast';
import useAppStore from '../store/appStore';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, BarChart, Bar } from 'recharts';

const degradationData = [
  { mode: 'All Sensors', accuracy: 0.96 },
  { mode: 'Ultrasonic + Camera', accuracy: 0.94 },
  { mode: 'Ultrasonic + Weight', accuracy: 0.89 },
  { mode: 'Ultrasonic Only', accuracy: 0.82 },
  { mode: 'Camera Only', accuracy: 0.75 },
];

const trainingHistory = Array.from({ length: 20 }, (_, i) => ({
  epoch: i + 1,
  train_loss: 0.8 * Math.exp(-i * 0.15) + 0.05 + Math.random() * 0.02,
  val_loss: 0.85 * Math.exp(-i * 0.12) + 0.08 + Math.random() * 0.03,
  accuracy: 0.65 + 0.3 * (1 - Math.exp(-i * 0.2)) + Math.random() * 0.02,
}));

export default function AIModels() {
  const { models, promoteModel, rollbackModel, uncertainSamples, resolveSample } = useAppStore();
  const [selectedModel, setSelectedModel] = useState(models[0]);
  const [tab, setTab] = useState('registry');

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <div className="tabs" style={{ alignSelf: 'flex-start' }}>
        {['registry', 'training', 'active-learning', 'degradation'].map(t => (
          <button key={t} className={`tab ${tab === t ? 'active' : ''}`} onClick={() => setTab(t)}>
            {t === 'registry' ? '📦 Registry' : t === 'training' ? '📈 Training' : t === 'active-learning' ? '🔄 Active Learning' : '📉 Sensor Dropout'}
          </button>
        ))}
      </div>

      {tab === 'registry' && (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
          <div className="card" style={{ padding: 0, overflow: 'hidden' }}>
            <div style={{ padding: '14px 18px', borderBottom: '1px solid var(--border-primary)' }}>
              <div className="card-title"><span className="icon">🤖</span> Models ({models.length})</div>
            </div>
            {models.map(m => (
              <div key={m.name} onClick={() => setSelectedModel(m)} style={{
                padding: '14px 18px', borderBottom: '1px solid var(--border-primary)', cursor: 'pointer',
                background: selectedModel?.name === m.name ? 'rgba(16,185,129,0.05)' : 'transparent',
              }}>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span style={{ fontWeight: 700, fontSize: '13px' }}>{m.name}</span>
                  <span className={`tag ${m.stage === 'Production' ? 'tag-low' : 'tag-info'}`}>{m.stage}</span>
                </div>
                <div style={{ fontSize: '11px', color: 'var(--text-secondary)', marginTop: '4px' }}>{m.desc}</div>
                <div style={{ fontSize: '10px', color: 'var(--text-tertiary)', marginTop: '4px' }}>v{m.version} • {m.updated}</div>
              </div>
            ))}
          </div>
          <div className="card">
            <div className="card-header">
              <div className="card-title"><span className="icon">📋</span> {selectedModel?.name}</div>
              <div style={{ display: 'flex', gap: '6px' }}>
                <button className="btn btn-sm btn-primary" onClick={() => {
                  promoteModel(selectedModel?.name);
                  toast.success(`${selectedModel?.name} promoted to Production`);
                }}>Promote</button>
                <button className="btn btn-sm btn-danger" onClick={() => {
                  rollbackModel(selectedModel?.name);
                  toast.success(`Rolled back ${selectedModel?.name}`);
                }}>Rollback</button>
              </div>
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '10px', marginBottom: '16px' }}>
              {selectedModel && Object.entries(selectedModel.metrics).map(([k, v]) => (
                <div key={k} className="stat-card" style={{ padding: '12px' }}>
                  <div className="stat-label">{k.replace(/_/g, ' ')}</div>
                  <div className="stat-value accent" style={{ fontSize: '20px' }}>
                    {typeof v === 'number' && v < 1 ? (v * 100).toFixed(1) + '%' : v}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {tab === 'training' && (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
          <div className="card">
            <div className="card-title" style={{ marginBottom: '16px' }}>📉 Training Loss</div>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={trainingHistory}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
                <XAxis dataKey="epoch" stroke="var(--text-tertiary)" fontSize={11} />
                <YAxis stroke="var(--text-tertiary)" fontSize={11} />
                <Tooltip contentStyle={{ background: 'var(--bg-elevated)', border: '1px solid var(--border-primary)', borderRadius: '8px' }} />
                <Legend />
                <Line type="monotone" dataKey="train_loss" stroke="#10b981" strokeWidth={2} dot={false} name="Train" />
                <Line type="monotone" dataKey="val_loss" stroke="#ef4444" strokeWidth={2} dot={false} name="Val" />
              </LineChart>
            </ResponsiveContainer>
          </div>
          <div className="card">
            <div className="card-title" style={{ marginBottom: '16px' }}>📈 Accuracy</div>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={trainingHistory}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
                <XAxis dataKey="epoch" stroke="var(--text-tertiary)" fontSize={11} />
                <YAxis stroke="var(--text-tertiary)" fontSize={11} domain={[0.6, 1.0]} />
                <Tooltip contentStyle={{ background: 'var(--bg-elevated)', border: '1px solid var(--border-primary)', borderRadius: '8px' }} />
                <Line type="monotone" dataKey="accuracy" stroke="#22c55e" strokeWidth={2.5} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {tab === 'active-learning' && (
        <div className="card">
          <div className="card-header">
            <div className="card-title">🔄 Uncertain Waste Samples ({uncertainSamples.length})</div>
            <button className="btn btn-primary btn-sm" onClick={() => {
              const tid = toast.loading('Starting active learning retraining...');
              setTimeout(() => toast.success('Retraining job submitted', { id: tid }), 1500);
            }}>Retrain Model</button>
          </div>
          <table className="data-table">
            <thead><tr><th>Sample</th><th>Confidence</th><th>Predicted Class</th><th>Reason</th><th>Actions</th></tr></thead>
            <tbody>
              {uncertainSamples.map(s => (
                <tr key={s.id}>
                  <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 600 }}>{s.id}</td>
                  <td style={{ fontFamily: 'var(--font-mono)', color: 'var(--accent-warning)' }}>{s.conf}</td>
                  <td>{s.predicted.replace(/_/g, ' ')}</td>
                  <td style={{ color: 'var(--text-secondary)' }}>{s.reason}</td>
                  <td><div style={{ display: 'flex', gap: '4px' }}>
                    <button className="btn btn-sm btn-primary" onClick={() => { resolveSample(s.id); toast.success(`Confirmed ${s.id}`); }}>✓</button>
                    <button className="btn btn-sm btn-secondary" onClick={() => toast('Edit label', { icon: '✏️' })}>✎</button>
                    <button className="btn btn-sm btn-danger" onClick={() => { resolveSample(s.id); toast.success(`Rejected ${s.id}`); }}>✕</button>
                  </div></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === 'degradation' && (
        <div className="card">
          <div className="card-title" style={{ marginBottom: '16px' }}>📉 Sensor Dropout — Accuracy Degradation</div>
          <ResponsiveContainer width="100%" height={350}>
            <BarChart data={degradationData} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
              <XAxis type="number" domain={[0.6, 1.0]} stroke="var(--text-tertiary)" fontSize={11} />
              <YAxis type="category" dataKey="mode" stroke="var(--text-tertiary)" fontSize={11} width={150} />
              <Tooltip contentStyle={{ background: 'var(--bg-elevated)', border: '1px solid var(--border-primary)', borderRadius: '8px' }} />
              <Bar dataKey="accuracy" fill="var(--accent-primary)" radius={[0, 6, 6, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
}
