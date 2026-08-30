import React, { useState, useEffect } from 'react';
import api from '../../api/client';
import { useNavigate } from 'react-router-dom';
import { FileText, ArrowLeft, Send } from 'lucide-react';

export const NewApplication = () => {
  const navigate = useNavigate();
  const [instruments, setInstruments] = useState([]);
  const [selectedInstrumentId, setSelectedInstrumentId] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    api.get('/instruments').then(res => {
      setInstruments(res.data);
      if (res.data.length > 0) setSelectedInstrumentId(res.data[0].id);
    });
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!selectedInstrumentId) return;
    setLoading(true);
    setError('');

    try {
      await api.post('/applications', { instrument_id: parseInt(selectedInstrumentId) });
      navigate('/dashboard');
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to submit application');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ maxWidth: '600px', margin: '0 auto', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
        <button onClick={() => navigate(-1)} className="btn btn-secondary btn-sm">
          <ArrowLeft size={16} /> Back
        </button>
        <div>
          <h2 style={{ fontSize: '1.5rem', color: 'var(--text-main)' }}>Submit Verification Request</h2>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>Apply for Officer On-Site Physical Inspection under Legal Metrology Rules</p>
        </div>
      </div>

      {error && (
        <div style={{ padding: '0.75rem 1rem', background: 'rgba(239,68,68,0.15)', border: '1px solid rgba(239,68,68,0.3)', color: '#f87171', borderRadius: 'var(--radius-sm)', fontSize: '0.85rem' }}>
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="glass-panel" style={{ padding: '2rem' }}>
        <div className="form-group">
          <label className="form-label">Select Registered Weighing Instrument</label>
          <select
            className="form-select"
            value={selectedInstrumentId}
            onChange={(e) => setSelectedInstrumentId(e.target.value)}
            required
          >
            {instruments.map(inst => (
              <option key={inst.id} value={inst.id}>
                {inst.instrument_number} - {inst.manufacturer} ({inst.model}) [{inst.capacity}kg, e={inst.verification_scale_interval * 1000}g]
              </option>
            ))}
          </select>
        </div>

        <div style={{ padding: '1rem', background: 'rgba(15,23,42,0.6)', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-light)', marginBottom: '1.5rem' }}>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
            <strong>Inspection Flow:</strong> Upon submission, an authorized Legal Metrology Officer will be assigned. The officer will conduct on-site physical load testing & corner eccentricity verification under OIML R-76 standards.
          </p>
        </div>

        <button type="submit" className="btn btn-primary" style={{ width: '100%' }} disabled={loading || instruments.length === 0}>
          <Send size={16} /> {loading ? 'Submitting Application...' : 'Submit Official Application'}
        </button>
      </form>
    </div>
  );
};

export default NewApplication;
