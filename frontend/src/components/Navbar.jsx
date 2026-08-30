import React from 'react';
import { useAuth } from '../hooks/useAuth';
import { Scale, LogOut, Smartphone, User, ShieldCheck } from 'lucide-react';
import { Link } from 'react-router-dom';

export const Navbar = ({ toggleOfflineSimulator }) => {
  const { user, logout } = useAuth();

  return (
    <header className="glass-panel" style={{ borderRadius: 0, borderTop: 0, borderLeft: 0, borderRight: 0, padding: '0.9rem 1.5rem', position: 'sticky', top: 0, zIndex: 50, background: 'rgba(9, 13, 22, 0.95)' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', maxWidth: '1400px', margin: '0 auto' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
          <div style={{ background: 'linear-gradient(135deg, #06b6d4, #2563eb)', padding: '0.5rem', borderRadius: '10px', display: 'flex' }}>
            <Scale size={24} color="#ffffff" />
          </div>
          <div>
            <h1 style={{ fontSize: '1.15rem', color: 'var(--text-main)', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              LEGAL METROLOGY <span style={{ fontSize: '0.7rem', padding: '0.15rem 0.4rem', borderRadius: '4px', background: 'rgba(6,182,212,0.2)', color: '#22d3ee', border: '1px solid rgba(6,182,212,0.4)', fontFamily: 'var(--font-mono)' }}>OIML R-76</span>
            </h1>
            <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Digital Instrument Verification & Certification Portal</p>
          </div>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          {toggleOfflineSimulator && (
            <button onClick={toggleOfflineSimulator} className="btn btn-secondary btn-sm" style={{ border: '1px dashed rgba(6,182,212,0.5)', color: '#22d3ee' }}>
              <Smartphone size={16} /> Offline Mobile App Demo
            </button>
          )}

          {user && (
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', paddingLeft: '1rem', borderLeft: '1px solid var(--border-light)' }}>
              <div style={{ textAlign: 'right' }}>
                <div style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-main)' }}>{user.name}</div>
                <div style={{ fontSize: '0.7rem', color: 'var(--primary)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>{user.role}</div>
              </div>
              <button onClick={logout} className="btn btn-secondary btn-sm" title="Log Out" style={{ padding: '0.4rem' }}>
                <LogOut size={16} />
              </button>
            </div>
          )}
        </div>
      </div>
    </header>
  );
};

export default Navbar;
