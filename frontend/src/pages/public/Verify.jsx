import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import axios from 'axios';
import { ShieldCheck, AlertTriangle, XCircle, Scale, Building2, Calendar, Award } from 'lucide-react';

export const PublicVerify = () => {
  const { token } = useParams();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    axios.get(`/api/v1/public/verify/${token}`)
      .then(res => setData(res.data))
      .catch(() => setData({ valid: false, status: 'INVALID', message: 'Verification server unavailable' }))
      .finally(() => setLoading(false));
  }, [token]);

  if (loading) return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', minHeight: '100vh', color: 'var(--text-muted)' }}>
      Verifying digital signature with Government Legal Metrology Database...
    </div>
  );

  const isValid = data?.valid;
  const isRevoked = data?.status === 'REVOKED';

  return (
    <div style={{ minHeight: '100vh', background: 'var(--bg-dark)', padding: '2rem 1rem', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
      <div style={{ width: '100%', maxWidth: '650px' }}>
        
        {/* Government Header */}
        <div style={{ textAlign: 'center', marginBottom: '2rem' }}>
          <div style={{ display: 'inline-flex', padding: '0.75rem', background: 'linear-gradient(135deg, #06b6d4, #2563eb)', borderRadius: '16px', color: '#fff', marginBottom: '0.75rem' }}>
            <Scale size={32} />
          </div>
          <h1 style={{ fontSize: '1.4rem', color: 'var(--text-main)' }}>GOVERNMENT OF INDIA LEGAL METROLOGY PORTAL</h1>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Official Public Instrument Verification Service (OIML R-76)</p>
        </div>

        {/* Verification Status Card */}
        <div className="glass-panel" style={{ padding: '2.5rem', borderTop: `6px solid ${isValid ? '#10b981' : isRevoked ? '#ef4444' : '#f59e0b'}` }}>
          
          <div style={{ textAlign: 'center', marginBottom: '2rem', paddingBottom: '1.5rem', borderBottom: '1px solid var(--border-light)' }}>
            <div style={{ display: 'inline-flex', padding: '0.75rem', borderRadius: '50%', background: isValid ? 'rgba(16,185,129,0.2)' : isRevoked ? 'rgba(239,68,68,0.2)' : 'rgba(245,158,11,0.2)', color: isValid ? '#34d399' : isRevoked ? '#f87171' : '#fbbf24', marginBottom: '0.75rem' }}>
              {isValid ? <ShieldCheck size={44} /> : isRevoked ? <AlertTriangle size={44} /> : <XCircle size={44} />}
            </div>
            
            <h2 style={{ fontSize: '1.8rem', color: isValid ? '#34d399' : isRevoked ? '#f87171' : '#fbbf24' }}>
              {isValid ? 'VERIFIED & VALID CERTIFICATE' : isRevoked ? 'CERTIFICATE REVOKED' : 'INVALID CERTIFICATE'}
            </h2>
            
            <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: '0.4rem' }}>
              {data?.message}
            </p>
          </div>

          {data?.certificate_number !== 'N/A' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                <div style={{ background: 'rgba(15,23,42,0.8)', padding: '1rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-light)' }}>
                  <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Certificate Number</span>
                  <p style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--primary)', fontFamily: 'var(--font-mono)' }}>{data?.certificate_number}</p>
                </div>
                <div style={{ background: 'rgba(15,23,42,0.8)', padding: '1rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-light)' }}>
                  <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Instrument Reg No</span>
                  <p style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>{data?.instrument_number}</p>
                </div>
              </div>

              <div style={{ background: 'rgba(15,23,42,0.8)', padding: '1rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-light)' }}>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Authorized Owner / Enterprise</span>
                <p style={{ fontSize: '1rem', fontWeight: 600, color: 'var(--text-main)', display: 'flex', alignItems: 'center', gap: '0.4rem', marginTop: '0.2rem' }}>
                  <Building2 size={16} color="var(--primary)" /> {data?.organization_name}
                </p>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1rem' }}>
                <div style={{ background: 'rgba(15,23,42,0.8)', padding: '0.85rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-light)' }}>
                  <span style={{ fontSize: '0.7rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Make & Model</span>
                  <p style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-main)' }}>{data?.manufacturer} ({data?.model})</p>
                </div>
                <div style={{ background: 'rgba(15,23,42,0.8)', padding: '0.85rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-light)' }}>
                  <span style={{ fontSize: '0.7rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Capacity / Class</span>
                  <p style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-main)' }}>{data?.capacity} ({data?.accuracy_class})</p>
                </div>
                <div style={{ background: 'rgba(15,23,42,0.8)', padding: '0.85rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-light)' }}>
                  <span style={{ fontSize: '0.7rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Interval (e)</span>
                  <p style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>{data?.verification_scale_interval}</p>
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                <div style={{ background: 'rgba(15,23,42,0.8)', padding: '0.85rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-light)' }}>
                  <span style={{ fontSize: '0.7rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Issue Date</span>
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-main)' }}>{data?.issue_date}</p>
                </div>
                <div style={{ background: 'rgba(15,23,42,0.8)', padding: '0.85rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-light)' }}>
                  <span style={{ fontSize: '0.7rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Expiry Date</span>
                  <p style={{ fontSize: '0.85rem', color: isValid ? '#34d399' : '#f87171', fontWeight: 600 }}>{data?.expiry_date}</p>
                </div>
              </div>
            </div>
          )}

          <div style={{ marginTop: '2rem', textAlign: 'center', fontSize: '0.75rem', color: 'var(--text-dim)' }}>
            Digitally signed & verified by Legal Metrology Cloud Engine &bull; Token: {token}
          </div>
        </div>
      </div>
    </div>
  );
};

export default PublicVerify;
