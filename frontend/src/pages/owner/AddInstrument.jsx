import React, { useState } from 'react';
import api from '../../api/client';
import { useNavigate } from 'react-router-dom';
import { Scale, Sparkles, Upload, ArrowLeft, CheckCircle2 } from 'lucide-react';

export const AddInstrument = () => {
  const navigate = useNavigate();

  const [formData, setFormData] = useState({
    instrument_number: 'WB-2026-002',
    manufacturer: 'CAS Corporation',
    model: 'SW-1A Heavy Scale',
    capacity: 30.0,
    verification_scale_interval: 0.01, // 10g in kg
    accuracy_class: 'III',
    location: 'Goods Dispatch Terminal B'
  });

  const [ocrLoading, setOcrLoading] = useState(false);
  const [ocrSuccess, setOcrSuccess] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleAIOCRExtract = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setOcrLoading(true);
    setOcrSuccess(false);
    setError('');

    const form = new FormData();
    form.append('file', file);

    try {
      const res = await api.post('/documents/upload', form, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      
      const ext = res.data.extracted_data;
      setFormData(prev => ({
        ...prev,
        manufacturer: ext.manufacturer || prev.manufacturer,
        model: ext.model || prev.model,
        instrument_number: ext.serial_number ? `WB-2026-${ext.serial_number}` : prev.instrument_number,
        capacity: ext.capacity ? parseFloat(ext.capacity) || 30.0 : prev.capacity,
        verification_scale_interval: 0.01,
        accuracy_class: ext.accuracy_class || 'III'
      }));

      setOcrSuccess(true);
    } catch (err) {
      setError('Failed to extract OCR metadata from document');
    } finally {
      setOcrLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      await api.post('/instruments', formData);
      navigate('/dashboard');
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to register instrument');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ maxWidth: '700px', margin: '0 auto', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
        <button onClick={() => navigate(-1)} className="btn btn-secondary btn-sm">
          <ArrowLeft size={16} /> Back
        </button>
        <div>
          <h2 style={{ fontSize: '1.5rem', color: 'var(--text-main)' }}>Register Weighing Instrument</h2>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>Non-Automatic Weighing Instrument (OIML R-76 Class III Standard)</p>
        </div>
      </div>

      {/* AI OCR Pre-fill Banner */}
      <div className="glass-panel-accent" style={{ padding: '1.5rem', borderRadius: 'var(--radius-md)' }}>
        <div style={{ display: 'flex', alignItems: 'flex-start', gap: '1rem' }}>
          <div style={{ background: 'rgba(6,182,212,0.2)', padding: '0.65rem', borderRadius: '12px', color: '#22d3ee' }}>
            <Sparkles size={24} />
          </div>
          <div style={{ flex: 1 }}>
            <h4 style={{ color: 'var(--text-main)', fontSize: '1rem', marginBottom: '0.2rem' }}>
              Assistive AI Document Auto-Fill
            </h4>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
              Upload calibration certificate, technical sheet, or manufacturer specification PDF/image to automatically extract serial, capacity & scale intervals.
            </p>

            <label className="btn btn-primary btn-sm" style={{ cursor: 'pointer', display: 'inline-flex' }}>
              <Upload size={16} /> {ocrLoading ? 'Analyzing Document with AI OCR...' : 'Upload & Auto-Extract Specs'}
              <input type="file" onChange={handleAIOCRExtract} accept="image/*,.pdf" style={{ display: 'none' }} disabled={ocrLoading} />
            </label>

            {ocrSuccess && (
              <span style={{ marginLeft: '1rem', color: '#34d399', fontSize: '0.85rem', display: 'inline-flex', alignItems: 'center', gap: '0.3rem' }}>
                <CheckCircle2 size={16} /> Specifications Extracted! Please verify details below.
              </span>
            )}
          </div>
        </div>
      </div>

      {error && (
        <div style={{ padding: '0.75rem 1rem', background: 'rgba(239,68,68,0.15)', border: '1px solid rgba(239,68,68,0.3)', color: '#f87171', borderRadius: 'var(--radius-sm)', fontSize: '0.85rem' }}>
          {error}
        </div>
      )}

      {/* Main Registration Form */}
      <form onSubmit={handleSubmit} className="glass-panel" style={{ padding: '2rem' }}>
        <div className="form-group">
          <label className="form-label">Instrument Registration Number</label>
          <input
            type="text"
            className="form-input"
            value={formData.instrument_number}
            onChange={(e) => setFormData({ ...formData, instrument_number: e.target.value })}
            required
          />
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
          <div className="form-group">
            <label className="form-label">Manufacturer Name</label>
            <input
              type="text"
              className="form-input"
              value={formData.manufacturer}
              onChange={(e) => setFormData({ ...formData, manufacturer: e.target.value })}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label">Model Number</label>
            <input
              type="text"
              className="form-input"
              value={formData.model}
              onChange={(e) => setFormData({ ...formData, model: e.target.value })}
              required
            />
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
          <div className="form-group">
            <label className="form-label">Max Capacity (kg)</label>
            <input
              type="number"
              step="0.1"
              className="form-input"
              value={formData.capacity}
              onChange={(e) => setFormData({ ...formData, capacity: parseFloat(e.target.value) })}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label">Verification Scale Interval e (kg)</label>
            <input
              type="number"
              step="0.001"
              className="form-input"
              value={formData.verification_scale_interval}
              onChange={(e) => setFormData({ ...formData, verification_scale_interval: parseFloat(e.target.value) })}
              required
            />
            <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>e = 0.01 kg corresponds to 10g scale division</span>
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
          <div className="form-group">
            <label className="form-label">Accuracy Class (OIML R-76)</label>
            <select
              className="form-select"
              value={formData.accuracy_class}
              onChange={(e) => setFormData({ ...formData, accuracy_class: e.target.value })}
            >
              <option value="III">Class III (Medium Accuracy - Trade & Commerce)</option>
              <option value="II">Class II (High Accuracy - Laboratory & Jewels)</option>
              <option value="IIII">Class IIII (Ordinary Accuracy)</option>
            </select>
          </div>

          <div className="form-group">
            <label className="form-label">Physical Facility Location</label>
            <input
              type="text"
              className="form-input"
              value={formData.location}
              onChange={(e) => setFormData({ ...formData, location: e.target.value })}
              required
            />
          </div>
        </div>

        <button type="submit" className="btn btn-primary" style={{ width: '100%', marginTop: '1rem' }} disabled={loading}>
          {loading ? 'Registering Instrument...' : 'Confirm & Register Weighing Scale'}
        </button>
      </form>
    </div>
  );
};

export default AddInstrument;
