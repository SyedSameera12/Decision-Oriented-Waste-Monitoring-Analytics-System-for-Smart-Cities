import { useState } from 'react';
import toast from 'react-hot-toast';
import useAppStore from '../store/appStore';

const priorityColors = {
  'ROUTINE': { bg: 'rgba(34,197,94,0.1)', color: '#22c55e', border: 'rgba(34,197,94,0.3)' },
  'PRIORITY': { bg: 'rgba(59,130,246,0.1)', color: '#3b82f6', border: 'rgba(59,130,246,0.3)' },
  'URGENT': { bg: 'rgba(245,158,11,0.1)', color: '#f59e0b', border: 'rgba(245,158,11,0.3)' },
  'EMERGENCY': { bg: 'rgba(239,68,68,0.1)', color: '#ef4444', border: 'rgba(239,68,68,0.3)' },
};

export default function MunicipalReports() {
  const { reports, addReport, updateReportStatus } = useAppStore();
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({
    title: '', priority: 'ROUTINE',
    includeCollections: true, includeOverflows: true, includeCompliance: true, includeRoutes: true,
  });

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <div className="data-grid grid-4">
        <div className="stat-card">
          <div className="stat-label">Total Reports</div>
          <div className="stat-value accent">{reports.length}</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Total Collections</div>
          <div className="stat-value success">{reports.reduce((s, r) => s + r.collections, 0)}</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Overflow Incidents</div>
          <div className="stat-value warning">{reports.reduce((s, r) => s + r.overflows, 0)}</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Avg Compliance</div>
          <div className="stat-value accent">{Math.round(reports.reduce((s, r) => s + r.compliance, 0) / reports.length)}%</div>
        </div>
      </div>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h2 style={{ fontSize: '16px', fontWeight: 700 }}>📋 Municipal Waste Reports</h2>
        <button className="btn btn-primary" onClick={() => setShowForm(!showForm)}>
          {showForm ? 'Cancel' : '+ Generate New Report'}
        </button>
      </div>

      {showForm && (
        <div className="card" style={{ borderColor: 'var(--border-accent)' }}>
          <div className="card-title" style={{ marginBottom: '16px' }}><span className="icon">📝</span> New Report Configuration</div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
            <div>
              <label style={{ fontSize: '11px', color: 'var(--text-secondary)', fontWeight: 600, display: 'block', marginBottom: '6px' }}>Report Title</label>
              <input type="text" value={form.title} onChange={e => setForm({...form, title: e.target.value})} placeholder="e.g., Zone A Weekly Summary" style={{
                width: '100%', padding: '8px 12px', background: 'var(--bg-primary)', border: '1px solid var(--border-primary)',
                borderRadius: 'var(--radius-sm)', color: 'var(--text-primary)', fontSize: '13px',
              }} />
            </div>
            <div>
              <label style={{ fontSize: '11px', color: 'var(--text-secondary)', fontWeight: 600, display: 'block', marginBottom: '6px' }}>Priority Level</label>
              <select value={form.priority} onChange={e => setForm({...form, priority: e.target.value})} style={{
                width: '100%', padding: '8px 12px', background: 'var(--bg-primary)', border: '1px solid var(--border-primary)',
                borderRadius: 'var(--radius-sm)', color: 'var(--text-primary)', fontSize: '13px',
              }}>
                {Object.keys(priorityColors).map(c => <option key={c} value={c}>{c}</option>)}
              </select>
            </div>
          </div>
          <div style={{ display: 'flex', gap: '16px', marginTop: '16px' }}>
            {[
              { key: 'includeCollections', label: 'Collection Data' },
              { key: 'includeOverflows', label: 'Overflow Events' },
              { key: 'includeCompliance', label: 'Compliance Metrics' },
              { key: 'includeRoutes', label: 'Route Analytics' },
            ].map(opt => (
              <label key={opt.key} style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '12px', color: 'var(--text-secondary)', cursor: 'pointer' }}>
                <input type="checkbox" checked={form[opt.key]} onChange={e => setForm({...form, [opt.key]: e.target.checked})}
                  style={{ accentColor: 'var(--accent-primary)' }} />
                {opt.label}
              </label>
            ))}
          </div>
          <div style={{ marginTop: '16px' }}>
            <button className="btn btn-primary" onClick={() => {
              if(!form.title) { toast.error('Title is required'); return; }
              const tid = toast.loading('Aggregating waste data & generating PDF...');
              const reportId = `RPT-${String(reports.length + 1).padStart(3,'0')}`;
              addReport({
                id: reportId, title: form.title, priority: form.priority,
                start: '2024-03-21 00:00', end: 'Just now', by: 'WMS-CURRENT',
                collections: Math.floor(Math.random() * 50) + 10,
                overflows: Math.floor(Math.random() * 8),
                compliance: 85 + Math.floor(Math.random() * 12),
                hasPdf: false
              });
              setTimeout(() => {
                updateReportStatus(reportId, { hasPdf: true });
                toast.success('Report generated successfully', { id: tid });
                setShowForm(false);
                setForm({...form, title: ''});
              }, 2500);
            }}>Generate PDF Report</button>
          </div>
        </div>
      )}

      <div className="card" style={{ padding: 0, overflow: 'hidden' }}>
        <table className="data-table">
          <thead>
            <tr><th>Report ID</th><th>Title</th><th>Priority</th><th>Period</th><th>Collections</th><th>Overflows</th><th>Compliance</th><th>Status</th></tr>
          </thead>
          <tbody>
            {reports.map(r => {
              const pc = priorityColors[r.priority] || priorityColors['ROUTINE'];
              return (
                <tr key={r.id}>
                  <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 600, fontSize: '12px' }}>{r.id}</td>
                  <td style={{ fontWeight: 600 }}>{r.title}</td>
                  <td>
                    <span style={{
                      display: 'inline-flex', padding: '3px 10px', borderRadius: '20px', fontSize: '10px', fontWeight: 700,
                      letterSpacing: '1px', background: pc.bg, color: pc.color, border: `1px solid ${pc.border}`,
                    }}>{r.priority}</span>
                  </td>
                  <td style={{ fontSize: '11px', color: 'var(--text-secondary)', fontFamily: 'var(--font-mono)' }}>
                    {r.start}<br/>{r.end}
                  </td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 600, textAlign: 'center' }}>{r.collections}</td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 600, color: 'var(--accent-danger)', textAlign: 'center' }}>{r.overflows}</td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 600, color: r.compliance >= 90 ? 'var(--accent-success)' : 'var(--accent-warning)', textAlign: 'center' }}>{r.compliance}%</td>
                  <td>
                    {r.hasPdf ? (
                      <button className="btn btn-sm btn-primary" onClick={() => toast.success(`Downloading ${r.title}.pdf`)}>📥 Download</button>
                    ) : (
                      <span className="tag tag-info">Generating...</span>
                    )}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      <div className="card">
        <div className="card-title" style={{ marginBottom: '12px' }}><span className="icon">📄</span> Report Template</div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '16px', fontSize: '12px', color: 'var(--text-secondary)' }}>
          <div>
            <div style={{ fontWeight: 600, color: 'var(--text-primary)', marginBottom: '6px' }}>Header</div>
            <ul style={{ paddingLeft: '16px', lineHeight: 1.8 }}>
              <li>Municipal authority seal</li>
              <li>Report serial number</li>
              <li>Date range & zone</li>
              <li>Prepared by</li>
            </ul>
          </div>
          <div>
            <div style={{ fontWeight: 600, color: 'var(--text-primary)', marginBottom: '6px' }}>Body</div>
            <ul style={{ paddingLeft: '16px', lineHeight: 1.8 }}>
              <li>Collection summary by zone</li>
              <li>Overflow incident timeline</li>
              <li>Compliance score breakdown</li>
              <li>Recycling rate analysis</li>
            </ul>
          </div>
          <div>
            <div style={{ fontWeight: 600, color: 'var(--text-primary)', marginBottom: '6px' }}>Output</div>
            <ul style={{ paddingLeft: '16px', lineHeight: 1.8 }}>
              <li>PDF with charts & tables</li>
              <li>Zone-wise heatmaps</li>
              <li>Trend comparison graphs</li>
              <li>~10 second generation time</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}
