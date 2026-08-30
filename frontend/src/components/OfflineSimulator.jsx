import React, { useState, useEffect } from 'react';
import api from '../api/client';
import { Smartphone, Wifi, WifiOff, RefreshCw, CheckCircle2, Save, X } from 'lucide-react';

export const OfflineSimulator = ({ onClose }) => {
  const [isOnline, setIsOnline] = useState(false); // Simulate offline mode by default
  const [queue, setQueue] = useState(() => {
    const saved = localStorage.getItem('offline_inspection_queue');
    return saved ? JSON.parse(saved) : [
      {
        application_id: 1,
        location: 'Remote Docking Station (Offline Field)',
        remarks: 'Captured via React Native field officer app without internet connection',
        observations: [
          { test_name: 'Accuracy Test (10 kg)', reference_load: 10.0, observed_value: 10.002 },
          { test_name: 'Max Capacity Test (30 kg)', reference_load: 30.0, observed_value: 30.005 }
        ]
      }
    ];
  });

  const [syncing, setSyncing] = useState(false);
  const [syncMessage, setSyncMessage] = useState('');

  useEffect(() => {
    localStorage.setItem('offline_inspection_queue', JSON.stringify(queue));
  }, [queue]);

  const handleAddLocalInspection = () => {
    const newItem = {
      application_id: 1,
      location: 'Remote Inspection Site #' + Math.floor(Math.random() * 100),
      remarks: 'Offline test measurement captured on mobile local storage',
      observations: [
        { test_name: 'Field Accuracy (15 kg)', reference_load: 15.0, observed_value: 15.004 }
      ]
    };
    setQueue([...queue, newItem]);
  };

  const handleSync = async () => {
    if (queue.length === 0) return;
    setSyncing(true);
    setSyncMessage('');

    try {
      const res = await api.post('/sync/offline-inspections', queue);
      setSyncMessage(`Synced ${res.data.synced_count} inspections to Legal Metrology database!`);
      setQueue([]);
      localStorage.removeItem('offline_inspection_queue');
    } catch (err) {
      setSyncMessage('Sync failed. Please ensure backend is reachable.');
    } finally {
      setSyncing(false);
    }
  };

  return (
    <div style={{ position: 'fixed', bottom: '20px', right: '20px', zIndex: 100, width: '380px' }} className="glass-panel-accent">
      <div style={{ padding: '1rem 1.25rem', borderBottom: '1px solid var(--border-light)', display: 'flex', alignItems: 'center', justifyContent: 'space-between', background: 'rgba(15,23,42,0.95)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <Smartphone size={20} color="var(--primary)" />
          <span style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--text-main)' }}>Offline Mobile App Simulator</span>
        </div>
        <button onClick={onClose} style={{ background: 'none', border: 'none', color: 'var(--text-muted)', cursor: 'pointer' }}>
          <X size={18} />
        </button>
      </div>

      <div style={{ padding: '1.25rem', display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        
        {/* Connection Toggle */}
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', background: 'rgba(15,23,42,0.8)', padding: '0.75rem', borderRadius: 'var(--radius-sm)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            {isOnline ? <Wifi size={18} color="#34d399" /> : <WifiOff size={18} color="#f87171" />}
            <span style={{ fontSize: '0.85rem', color: isOnline ? '#34d399' : '#f87171', fontWeight: 600 }}>
              {isOnline ? 'ONLINE CONNECTED' : 'OFFLINE MODE (No Internet)'}
            </span>
          </div>

          <button onClick={() => setIsOnline(!isOnline)} className="btn btn-secondary btn-sm" style={{ fontSize: '0.75rem' }}>
            Toggle {isOnline ? 'Offline' : 'Online'}
          </button>
        </div>

        {/* Offline Queue Count */}
        <div style={{ background: 'rgba(15,23,42,0.6)', padding: '0.75rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-light)' }}>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Local AsyncStorage Queue</span>
          <p style={{ fontSize: '1.1rem', fontWeight: 600, color: 'var(--primary)', marginTop: '0.2rem' }}>
            {queue.length} Inspection Records Pending Sync
          </p>
        </div>

        {syncMessage && (
          <div style={{ padding: '0.65rem 0.85rem', borderRadius: 'var(--radius-sm)', background: 'rgba(16,185,129,0.15)', border: '1px solid rgba(16,185,129,0.3)', color: '#34d399', fontSize: '0.8rem' }}>
            {syncMessage}
          </div>
        )}

        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <button onClick={handleAddLocalInspection} className="btn btn-secondary btn-sm" style={{ flex: 1 }}>
            <Save size={14} /> Record Offline Test
          </button>
          <button onClick={handleSync} className="btn btn-primary btn-sm" style={{ flex: 1 }} disabled={!isOnline || queue.length === 0 || syncing}>
            <RefreshCw size={14} className={syncing ? 'spin' : ''} /> {syncing ? 'Syncing...' : 'Auto-Sync Queue'}
          </button>
        </div>
      </div>
    </div>
  );
};

export default OfflineSimulator;
