import React, { useState, useEffect } from 'react';
import api from '../../api/client';
import { useParams, useNavigate } from 'react-router-dom';
import StatusBadge from '../../components/StatusBadge';
import { ShieldCheck, Download, QrCode, ArrowLeft, ExternalLink, Award } from 'lucide-react';

export const CertificateView = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [cert, setCert] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get('/certificates').then(res => {
      const found = res.data.find(c => c.application_id === parseInt(id) || c.id === parseInt(id));
      setCert(found || null);
    }).finally(() => setLoading(false));
  }, [id]);

  if (loading) return <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)' }}>Loading Digital Certificate...</div>;
  if (!cert) return <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)' }}>No Certificate issued yet for this application.</div>;

  const publicVerifyUrl = `${window.location.origin}/verify/${cert.verification_token}`;

  return (
    <div style={{ maxWidth: '800px', margin: '0 auto', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <button onClick={() => navigate(-1)} className="btn btn-secondary btn-sm">
          <ArrowLeft size={16} /> Back
        </button>
        <StatusBadge status={cert.status} />
      </div>

      {/* Main Certificate Card */}
      <div className="glass-panel" style={{ padding: '2.5rem', borderTop: '6px solid var(--primary)', background: 'linear-gradient(180deg, rgba(15,23,42,0.95) 0%, rgba(9,13,22,0.95) 100%)' }}>
        <div style={{ textAlign: 'center', marginBottom: '2rem', borderBottom: '1px solid var(--border-light)', paddingBottom: '1.5rem' }}>
          <div style={{ display: 'inline-flex', padding: '0.75rem', background: 'rgba(6,182,212,0.15)', borderRadius: '50%', color: '#22d3ee', marginBottom: '0.75rem' }}>
            <Award size={36} />
          </div>
          <h2 style={{ fontSize: '1.6rem', color: 'var(--text-main)' }}>GOVERNMENT LEGAL METROLOGY DEPARTMENT</h2>
          <h3 style={{ fontSize: '1.1rem', color: 'var(--primary)', fontWeight: 600, marginTop: '0.2rem' }}>
            DIGITAL CERTIFICATE OF VERIFICATION (OIML R-76)
          </h3>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '0.4rem', fontFamily: 'var(--font-mono)' }}>
            Certificate Number: <span style={{ color: 'var(--text-main)', fontWeight: 600 }}>{cert.certificate_number}</span>
          </p>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '2rem', alignItems: 'center' }}>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <div>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Verification Status</span>
              <p style={{ fontSize: '1rem', color: '#34d399', fontWeight: 600 }}>Statutory Verification Active & Verified</p>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
              <div>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Issue Date</span>
                <p style={{ fontSize: '0.95rem', color: 'var(--text-main)' }}>{new Date(cert.issue_date).toLocaleDateString()}</p>
              </div>
              <div>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Valid Until</span>
                <p style={{ fontSize: '0.95rem', color: 'var(--text-main)' }}>{new Date(cert.expiry_date).toLocaleDateString()}</p>
              </div>
            </div>

            <div>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Verification Token</span>
              <p style={{ fontSize: '0.85rem', fontFamily: 'var(--font-mono)', color: 'var(--primary)' }}>{cert.verification_token}</p>
            </div>
          </div>

          {/* QR Preview Box */}
          <div style={{ textAlign: 'center', background: 'rgba(15,23,42,0.8)', padding: '1.25rem', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-light)' }}>
            {cert.qr_data ? (
              <img src={cert.qr_data} alt="QR Code Token" style={{ width: '140px', height: '140px', borderRadius: '8px', background: '#fff', padding: '6px' }} />
            ) : (
              <QrCode size={120} color="var(--primary)" />
            )}
            <p style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: '0.6rem' }}>
              Scan QR for live public verification
            </p>
          </div>
        </div>

        {/* Action Buttons */}
        <div style={{ display: 'flex', gap: '1rem', marginTop: '2rem', paddingTop: '1.5rem', borderTop: '1px solid var(--border-light)' }}>
          <a href={`http://127.0.0.1:8000/storage/certificates/cert_${cert.certificate_number}.pdf`} target="_blank" rel="noreferrer" className="btn btn-primary" style={{ flex: 1 }}>
            <Download size={18} /> Download Official PDF Certificate
          </a>
          <a href={publicVerifyUrl} target="_blank" rel="noreferrer" className="btn btn-secondary">
            <ExternalLink size={18} /> Test Public QR Link
          </a>
        </div>
      </div>
    </div>
  );
};

export default CertificateView;
