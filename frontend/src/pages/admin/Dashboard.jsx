import React, { useState, useEffect } from 'react';
import api from '../../api/client';
import MetricCard from '../../components/MetricCard';
import StatusBadge from '../../components/StatusBadge';
import { KeyRound, Users, Scale, FileText, CheckCircle2, AlertTriangle, ShieldAlert } from 'lucide-react';

export const AdminDashboard = () => {
  const [summary, setSummary] = useState(null);
  const [certificates, setCertificates] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = () => {
    Promise.all([
      api.get('/dashboard/summary'),
      api.get('/certificates')
    ]).then(([sumRes, certRes]) => {
      setSummary(sumRes.data.kpi);
      setCertificates(certRes.data);
    }).finally(() => setLoading(false));
  };

  const handleRevoke = async (certId) => {
    if (!window.confirm("Are you sure you want to REVOKE this official metrology certificate? The QR code status will immediately show REVOKED across the public verification portal.")) return;
    try {
      await api.post(`/certificates/${certId}/revoke`);
      fetchData();
    } catch (err) {
      alert("Failed to revoke certificate");
    }
  };

  if (loading) return <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)' }}>Loading Master Admin Portal...</div>;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
      <div>
        <h2 style={{ fontSize: '1.75rem', color: 'var(--text-main)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <KeyRound size={28} color="#c084fc" /> Chief Controller of Legal Metrology Dashboard
        </h2>
        <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: '0.2rem' }}>
          System-wide Governance, Audit Monitoring, and Certificate Lifecycle Management.
        </p>
      </div>

      {/* KPI Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '1.25rem' }}>
        <MetricCard title="System Users" value={summary?.total_users || 0} icon={Users} color="violet" />
        <MetricCard title="Registered Scales" value={summary?.total_instruments || 0} icon={Scale} color="cyan" />
        <MetricCard title="Active Certificates" value={summary?.active_certificates || 0} icon={CheckCircle2} color="emerald" />
        <MetricCard title="Revoked Certificates" value={summary?.revoked_certificates || 0} icon={AlertTriangle} color="amber" />
      </div>

      {/* Certificate Revocation Control Table */}
      <div className="glass-panel" style={{ padding: '1.5rem' }}>
        <div style={{ marginBottom: '1.2rem' }}>
          <h3 style={{ fontSize: '1.1rem', color: 'var(--text-main)' }}>Issued Certificate Governance & Revocation</h3>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Revoking a certificate updates the backend server state immediately so scanning the QR code returns REVOKED.</p>
        </div>

        <div className="data-table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>Cert Number</th>
                <th>Verification Token</th>
                <th>Issue Date</th>
                <th>Expiry Date</th>
                <th>Status</th>
                <th>Revocation Governance</th>
              </tr>
            </thead>
            <tbody>
              {certificates.length === 0 ? (
                <tr><td colSpan="6" style={{ textAlign: 'center', color: 'var(--text-muted)' }}>No issued certificates</td></tr>
              ) : (
                certificates.map((cert) => (
                  <tr key={cert.id}>
                    <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 600 }}>{cert.certificate_number}</td>
                    <td style={{ fontFamily: 'var(--font-mono)', color: 'var(--primary)' }}>{cert.verification_token}</td>
                    <td>{new Date(cert.issue_date).toLocaleDateString()}</td>
                    <td>{new Date(cert.expiry_date).toLocaleDateString()}</td>
                    <td><StatusBadge status={cert.status} /></td>
                    <td>
                      {cert.status === 'ACTIVE' ? (
                        <button onClick={() => handleRevoke(cert.id)} className="btn btn-danger btn-sm">
                          <ShieldAlert size={14} /> Revoke Certificate
                        </button>
                      ) : (
                        <span style={{ fontSize: '0.8rem', color: '#f87171', fontWeight: 600 }}>Revoked</span>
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

export default AdminDashboard;
