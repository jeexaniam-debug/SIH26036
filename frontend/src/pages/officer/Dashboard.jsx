import React, { useState, useEffect } from 'react';
import api from '../../api/client';
import MetricCard from '../../components/MetricCard';
import StatusBadge from '../../components/StatusBadge';
import { ShieldCheck, FileCheck, ClipboardList, CheckCircle2, Play } from 'lucide-react';
import { Link } from 'react-router-dom';

export const OfficerDashboard = () => {
  const [summary, setSummary] = useState(null);
  const [applications, setApplications] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get('/dashboard/summary'),
      api.get('/applications')
    ]).then(([sumRes, appRes]) => {
      setSummary(sumRes.data.kpi);
      setApplications(appRes.data);
    }).finally(() => setLoading(false));
  }, []);

  if (loading) return <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)' }}>Loading Officer Workstation...</div>;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
      <div>
        <h2 style={{ fontSize: '1.75rem', color: 'var(--text-main)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <ShieldCheck size={28} color="#06b6d4" /> Legal Metrology Officer Workstation
        </h2>
        <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: '0.2rem' }}>
          On-Site Physical Inspection & OIML R-76 Technical Validation Engine Execution.
        </p>
      </div>

      {/* KPI Metrics */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '1.25rem' }}>
        <MetricCard title="Assigned Requests" value={summary?.assigned_applications || 0} icon={ClipboardList} color="cyan" />
        <MetricCard title="Pending Inspections" value={summary?.pending_inspections || 0} icon={FileCheck} color="amber" />
        <MetricCard title="Completed Validations" value={summary?.completed_inspections || 0} icon={CheckCircle2} color="emerald" />
      </div>

      {/* Assigned Inspection Queue */}
      <div className="glass-panel" style={{ padding: '1.5rem' }}>
        <div style={{ marginBottom: '1.2rem' }}>
          <h3 style={{ fontSize: '1.1rem', color: 'var(--text-main)' }}>Assigned Verification Queue</h3>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Conduct physical load tests & execute OIML R-76 rule engine</p>
        </div>

        <div className="data-table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>App Number</th>
                <th>Instrument Reg No</th>
                <th>Manufacturer & Model</th>
                <th>Capacity / Interval</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {applications.length === 0 ? (
                <tr><td colSpan="6" style={{ textAlign: 'center', color: 'var(--text-muted)' }}>No assigned inspections in queue</td></tr>
              ) : (
                applications.map((app) => (
                  <tr key={app.id}>
                    <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 600 }}>{app.application_number}</td>
                    <td style={{ color: 'var(--primary)', fontWeight: 600 }}>{app.instrument?.instrument_number}</td>
                    <td>{app.instrument?.manufacturer} ({app.instrument?.model})</td>
                    <td style={{ fontFamily: 'var(--font-mono)' }}>{app.instrument?.capacity}kg (e={app.instrument?.verification_scale_interval * 1000}g)</td>
                    <td><StatusBadge status={app.status} /></td>
                    <td>
                      <Link to={`/officer/inspection/${app.id}`} className="btn btn-primary btn-sm">
                        <Play size={14} /> Conduct Inspection
                      </Link>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default OfficerDashboard;
