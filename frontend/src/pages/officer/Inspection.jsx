import React, { useState, useEffect } from 'react';
import api from '../../api/client';
import { useParams, useNavigate } from 'react-router-dom';
import { ShieldCheck, Play, ArrowLeft, Plus, Trash2, CheckCircle2 } from 'lucide-react';

export const OfficerInspection = () => {
  const { id } = useParams(); // application_id
  const navigate = useNavigate();

  const [application, setApplication] = useState(null);
  const [inspectionId, setInspectionId] = useState(null);
  const [loading, setLoading] = useState(true);

  // Pre-filled standard OIML R-76 test suite for 30kg scale (e=10g)
  const [observations, setObservations] = useState([
    { test_name: 'Zero Load Setting', reference_load: 0.0, observed_value: 0.000, unit: 'kg' },
    { test_name: 'Accuracy Test (5 kg - 500e)', reference_load: 5.0, observed_value: 5.002, unit: 'kg' },
    { test_name: 'Accuracy Test (15 kg - 1500e)', reference_load: 15.0, observed_value: 15.004, unit: 'kg' },
    { test_name: 'Max Capacity Test (30 kg - 3000e)', reference_load: 30.0, observed_value: 30.008, unit: 'kg' },
    { test_name: 'Eccentricity Corner Test A', reference_load: 10.0, observed_value: 10.003, corner_position: 'Corner A', unit: 'kg' },
  ]);

  const [remarks, setRemarks] = useState('Standard physical load inspection executed. Visual seal intact.');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    api.get(`/applications/${id}`).then(res => {
      setApplication(res.data);
    }).finally(() => setLoading(false));
  }, [id]);

  const handleAddObservation = () => {
    setObservations([...observations, { test_name: 'Accuracy Test', reference_load: 10.0, observed_value: 10.000, unit: 'kg' }]);
  };

  const handleRemoveObservation = (index) => {
    setObservations(observations.filter((_, i) => i !== index));
  };

  const handleObservationChange = (index, field, value) => {
    const updated = [...observations];
    updated[index][field] = field === 'reference_load' || field === 'observed_value' ? parseFloat(value) || 0 : value;
    setObservations(updated);
  };

  const handleRunValidation = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setError('');

    try {
      // 1. Create or get inspection record
      const inspRes = await api.post('/inspections', {
        application_id: parseInt(id),
        location: application?.instrument?.location || 'On-Site Verification Dock',
        remarks: remarks
      });
      const inspId = inspRes.data.id;

      // 2. Submit test observations
      await api.post(`/inspections/${inspId}/results`, observations);

      // 3. Execute OIML R-76 Validation Engine!
      await api.post(`/inspections/${inspId}/validate`);

      navigate(`/officer/validation/${inspId}`);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to execute OIML R-76 validation');
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) return <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)' }}>Loading Inspection Protocol...</div>;

  const inst = application?.instrument;

  return (
    <div style={{ maxWidth: '900px', margin: '0 auto', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
        <button onClick={() => navigate(-1)} className="btn btn-secondary btn-sm">
          <ArrowLeft size={16} /> Back
        </button>
        <div>
          <h2 style={{ fontSize: '1.5rem', color: 'var(--text-main)' }}>Physical Inspection & Load Testing</h2>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
            Application <span style={{ color: 'var(--primary)', fontFamily: 'var(--font-mono)' }}>{application?.application_number}</span>
          </p>
        </div>
      </div>

      {/* Instrument Spec Banner */}
      <div className="glass-panel" style={{ padding: '1.25rem', background: 'rgba(15,23,42,0.85)' }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '1rem' }}>
          <div>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>Instrument Reg</span>
            <p style={{ fontWeight: 600, color: 'var(--primary)', fontFamily: 'var(--font-mono)' }}>{inst?.instrument_number}</p>
          </div>
          <div>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>Manufacturer/Model</span>
            <p style={{ fontWeight: 600, color: 'var(--text-main)' }}>{inst?.manufacturer} ({inst?.model})</p>
          </div>
          <div>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>Capacity (Max)</span>
            <p style={{ fontWeight: 600, color: 'var(--text-main)' }}>{inst?.capacity} kg</p>
          </div>
          <div>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>Interval e / Class</span>
            <p style={{ fontWeight: 600, color: 'var(--text-main)' }}>{inst?.verification_scale_interval * 1000}g (Class {inst?.accuracy_class})</p>
          </div>
        </div>
      </div>

      {error && (
        <div style={{ padding: '0.75rem 1rem', background: 'rgba(239,68,68,0.15)', border: '1px solid rgba(239,68,68,0.3)', color: '#f87171', borderRadius: 'var(--radius-sm)', fontSize: '0.85rem' }}>
          {error}
        </div>
      )}

      {/* Observation Entry Table */}
      <form onSubmit={handleRunValidation} className="glass-panel" style={{ padding: '1.75rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1rem' }}>
          <div>
            <h3 style={{ fontSize: '1.1rem', color: 'var(--text-main)' }}>Physical Measurement Observations</h3>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Record reference standard weights & scale observed readings</p>
          </div>
          <button type="button" onClick={handleAddObservation} className="btn btn-secondary btn-sm">
            <Plus size={14} /> Add Load Test
          </button>
        </div>

        <div className="data-table-container" style={{ marginBottom: '1.5rem' }}>
          <table className="data-table">
            <thead>
              <tr>
                <th>Test Description</th>
                <th>Reference Standard (kg)</th>
                <th>Observed Reading (kg)</th>
                <th>Observed Error (kg)</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {observations.map((obs, idx) => {
                const err = (obs.observed_value - obs.reference_load).toFixed(4);
                return (
                  <tr key={idx}>
                    <td>
                      <input
                        type="text"
                        className="form-input"
                        style={{ padding: '0.4rem 0.6rem', fontSize: '0.85rem' }}
                        value={obs.test_name}
                        onChange={(e) => handleObservationChange(idx, 'test_name', e.target.value)}
                        required
                      />
                    </td>
                    <td>
                      <input
                        type="number"
                        step="0.001"
                        className="form-input"
                        style={{ padding: '0.4rem 0.6rem', fontSize: '0.85rem', width: '110px', fontFamily: 'var(--font-mono)' }}
                        value={obs.reference_load}
                        onChange={(e) => handleObservationChange(idx, 'reference_load', e.target.value)}
                        required
                      />
                    </td>
                    <td>
                      <input
                        type="number"
                        step="0.001"
                        className="form-input"
                        style={{ padding: '0.4rem 0.6rem', fontSize: '0.85rem', width: '110px', fontFamily: 'var(--font-mono)' }}
                        value={obs.observed_value}
                        onChange={(e) => handleObservationChange(idx, 'observed_value', e.target.value)}
                        required
                      />
                    </td>
                    <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 600, color: parseFloat(err) === 0 ? '#34d399' : '#fbbf24' }}>
                      {parseFloat(err) > 0 ? `+${err}` : err} kg
                    </td>
                    <td>
                      <button type="button" onClick={() => handleRemoveObservation(idx)} className="btn btn-secondary btn-sm" style={{ padding: '0.3rem', color: '#f87171' }}>
                        <Trash2 size={14} />
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        <div className="form-group">
          <label className="form-label">Inspector Officer Remarks</label>
          <textarea
            className="form-textarea"
            rows="2"
            value={remarks}
            onChange={(e) => setRemarks(e.target.value)}
          />
        </div>

        <button type="submit" className="btn btn-primary" style={{ width: '100%', padding: '0.85rem', fontSize: '1rem' }} disabled={submitting}>
          <Play size={18} /> {submitting ? 'Executing Engine & Validating...' : 'RUN OIML R-76 VALIDATION ENGINE'}
        </button>
      </form>
    </div>
  );
};

export default OfficerInspection;
