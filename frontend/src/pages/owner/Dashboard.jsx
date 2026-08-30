import React, { useState, useEffect } from 'react';
import api from '../../api/client';
import MetricCard from '../../components/MetricCard';
import StatusBadge from '../../components/StatusBadge';
import { Scale, FileText, CheckCircle2, Clock, PlusCircle, ExternalLink } from 'lucide-react';
import { Link } from 'react-router-dom';

export const OwnerDashboard = () => {
  const [summary, setSummary] = useState(null);
  const [instruments, setInstruments] = useState([]);
  const [applications, setApplications] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get('/dashboard/summary'),
      api.get('/instruments'),
      api.get('/applications')
    ]).then(([sumRes, instRes, appRes]) => {
      setSummary(sumRes.data.kpi);
      setInstruments(instRes.data);
      setApplications(appRes.data);
    }).finally(() => setLoading(false));
  }, []);

  if (loading) return <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)' }}>Loading Owner Dashboard...</div>;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
      <div>
        <h2 style={{ fontSize: '1.75rem', color: 'var(--text-main)' }}>Business Owner Portal</h2>
        <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: '0.2rem' }}>
          Manage Non-Automatic Weighing Instruments (NAWI) & OIML R-76 statutory verification requests.
        </p>
      </div>

      {/* KPI Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '1.25rem' }}>
        <MetricCard title="Registered Instruments" value={summary?.total_instruments || 0} icon={Scale} color="cyan" />
        <MetricCard title="Total Applications" value={summary?.total_applications || 0} icon={FileText} color="violet" />
        <MetricCard title="Pending Verifications" value={summary?.pending_applications || 0} icon={Clock} color="amber" />
        <MetricCard title="Active Certificates" value={summary?.active_certificates || 0} icon={CheckCircle2} color="emerald" />
      </div>

      {/* Registered Instruments Table */}
      <div className="glass-panel" style={{ padding: '1.5rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.2rem' }}>
          <div>
            <h3 style={{ fontSize: '1.1rem', color: 'var(--text-main)' }}>Registered Weighing Instruments</h3>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Class III & Class II Weighing Scales</p>
          </div>
          <Link to="/instruments/new" className="btn btn-primary btn-sm">
            <PlusCircle size={16} /> Register Scale (AI OCR)
          </Link>
        </div>

        <div className="data-table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>Reg Number</th>
                <th>Manufacturer & Model</th>
                <th>Capacity (Max)</th>
                <th>Interval (e)</th>
                <th>Class</th>
                <th>Location</th>
              </tr>
            </thead>
            <tbody>
              {instruments.length === 0 ? (
                <tr><td colSpan="6" style={{ textAlign: 'center', color: 'var(--text-muted)' }}>No instruments registered yet</td></tr>
              ) : (
                instruments.map((inst) => (
                  <tr key={inst.id}>
                    <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 600, color: 'var(--primary)' }}>{inst.instrument_number}</td>
                    <td>{inst.manufacturer} ({inst.model})</td>
                    <td>{inst.capacity} kg</td>
                    <td style={{ fontFamily: 'var(--font-mono)' }}>{inst.verification_scale_interval * 1000} g</td>
                    <td><span className="badge badge-submitted">Class {inst.accuracy_class}</span></td>
                    <td>{inst.location}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Applications Table */}
      <div className="glass-panel" style={{ padding: '1.5rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.2rem' }}>
          <div>
            <h3 style={{ fontSize: '1.1rem', color: 'var(--text-main)' }}>Verification Applications</h3>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Track physical inspection & certificate progress</p>
          </div>
          <Link to="/applications/new" className="btn btn-secondary btn-sm">
            <PlusCircle size={16} /> New Verification Request
          </Link>
        </div>

        <div className="data-table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>Application No</th>
                <th>Scale Number</th>
                <th>Status</th>
                <th>Submitted Date</th>
                <th>Assigned Officer</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {applications.length === 0 ? (
                <tr><td colSpan="6" style={{ textAlign: 'center', color: 'var(--text-muted)' }}>No verification applications submitted</td></tr>
              ) : (
                applications.map((app) => (
                  <tr key={app.id}>
                    <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 600 }}>{app.application_number}</td>
                    <td>{app.instrument?.instrument_number || 'N/A'}</td>
                    <td><StatusBadge status={app.status} /></td>
                    <td>{new Date(app.submitted_at).toLocaleDateString()}</td>
                    <td>{app.assigned_officer?.name || 'Pending Assignment'}</td>
                    <td>
                      {app.status === 'CERTIFIED' && (
                        <Link to={`/certificates/${app.id}`} className="btn btn-success btn-sm">
                          <ExternalLink size={14} /> Certificate & QR
                        </Link>
                      )}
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

export default OwnerDashboard;
