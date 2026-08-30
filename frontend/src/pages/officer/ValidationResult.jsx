import React, { useState, useEffect } from 'react';
import api from '../../api/client';
import { useParams, useNavigate } from 'react-router-dom';
import StatusBadge from '../../components/StatusBadge';
import { CheckCircle2, XCircle, Award, ArrowLeft, Cpu, ShieldCheck } from 'lucide-react';

export const ValidationResult = () => {
  const { id } = useParams(); // inspection_id
  const navigate = useNavigate();

  const [inspection, setInspection] = useState(null);
  const [validation, setValidation] = useState(null);
  const [loading, setLoading] = useState(true);
  const [generatingCert, setGeneratingCert] = useState(false);

  useEffect(() => {
    api.get(`/inspections/${id}`).then(res => {
      setInspection(res.data);
      // Run or fetch engine validation result
      return api.post(`/inspections/${id}/validate`);
    }).then(valRes => {
      setValidation(valRes.data);
    }).finally(() => setLoading(false));
  }, [id]);

  const handleGenerateCertificate = async () => {
    if (!inspection) return;
    setGeneratingCert(true);
    try {
      const certRes = await api.post(`/certificates/generate?application_id=${inspection.application_id}`);
      navigate(`/certificates/${certRes.data.id}`);
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to generate certificate');
    } finally {
      setGeneratingCert(false);
    }
  };

  if (loading) return <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)' }}>Executing OIML R-76 Validation Rules Engine...</div>;

  const isPass = validation?.overall_result === 'PASS';

  return (
    <div style={{ maxWidth: '850px', margin: '0 auto', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <button onClick={() => navigate('/officer/dashboard')} className="btn btn-secondary btn-sm">
          <ArrowLeft size={16} /> Back to Dashboard
        </button>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', color: 'var(--primary)', fontFamily: 'var(--font-mono)', fontSize: '0.85rem' }}>
          <Cpu size={18} /> OIML R 76-1:2006 Engine Result
        </div>
      </div>

      {/* Main Overall Pass/Fail Result Banner */}
      <div className="glass-panel" style={{ padding: '2.5rem', textAlign: 'center', borderTop: `6px solid ${isPass ? '#10b981' : '#ef4444'}`, background: isPass ? 'linear-gradient(180deg, rgba(16,185,129,0.12) 0%, rgba(15,23,42,0.9) 100%)' : 'linear-gradient(180deg, rgba(239,68,68,0.12) 0%, rgba(15,23,42,0.9) 100%)' }}>
        <div style={{ display: 'inline-flex', padding: '1rem', borderRadius: '50%', background: isPass ? 'rgba(16,185,129,0.2)' : 'rgba(239,68,68,0.2)', color: isPass ? '#34d399' : '#f87171', marginBottom: '1rem' }}>
          {isPass ? <CheckCircle2 size={48} /> : <XCircle size={48} />}
        </div>
        <h2 style={{ fontSize: '2.2rem', color: 'var(--text-main)', letterSpacing: '0.02em' }}>
          OIML R-76 VALIDATION: <span style={{ color: isPass ? '#34d399' : '#f87171' }}>{validation?.overall_result}</span>
        </h2>
        <p style={{ fontSize: '0.9rem', color: 'var(--text-muted)', marginTop: '0.4rem' }}>
          Standard: <strong>{validation?.standard}</strong> | Instrument Class: <strong>Class {validation?.instrument_class}</strong> | Max Capacity: <strong>{validation?.capacity_kg} kg</strong>
        </p>

        {isPass && (
          <button onClick={handleGenerateCertificate} className="btn btn-success" style={{ marginTop: '1.5rem', padding: '0.85rem 2rem', fontSize: '1rem' }} disabled={generatingCert}>
            <Award size={20} /> {generatingCert ? 'Issuing Digital Certificate...' : 'Generate Official Certificate & Server QR'}
          </button>
        )}
      </div>

      {/* Per-Test MPE Compliance Breakdown Table */}
      <div className="glass-panel" style={{ padding: '1.5rem' }}>
        <h3 style={{ fontSize: '1.1rem', color: 'var(--text-main)', marginBottom: '1rem' }}>
          OIML Maximum Permissible Error (MPE) Calculation Details
        </h3>

        <div className="data-table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>Test Parameter</th>
                <th>Ref Load</th>
                <th>Observed</th>
                <th>Error</th>
                <th>MPE Allowed</th>
                <th>Result</th>
                <th>Evaluation Remarks</th>
              </tr>
            </thead>
            <tbody>
              {validation?.tests.map((test, idx) => (
                <tr key={idx}>
                  <td style={{ fontWeight: 600 }}>{test.name}</td>
                  <td style={{ fontFamily: 'var(--font-mono)' }}>{test.reference_load} kg</td>
                  <td style={{ fontFamily: 'var(--font-mono)' }}>{test.observed_value} kg</td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 600, color: test.error === 0 ? '#34d399' : '#fbbf24' }}>
                    {test.error > 0 ? `+${test.error}` : test.error} kg
                  </td>
                  <td style={{ fontFamily: 'var(--font-mono)' }}>&plusmn;{test.mpe_allowed} kg</td>
                  <td>
                    <span className={`badge ${test.result === 'PASS' ? 'badge-pass' : 'badge-fail'}`}>
                      {test.result}
                    </span>
                  </td>
                  <td style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{test.remarks}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default ValidationResult;
