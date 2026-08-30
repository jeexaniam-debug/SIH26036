import React from 'react';
import { NavLink } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { LayoutDashboard, Scale, FileText, PlusCircle, CheckCircle2, ShieldAlert, QrCode } from 'lucide-react';

export const Sidebar = () => {
  const { user } = useAuth();
  if (!user) return null;

  const role = user.role;

  return (
    <aside style={{ width: '250px', background: 'rgba(15, 23, 42, 0.7)', borderRight: '1px solid var(--border-light)', minHeight: 'calc(100vh - 65px)', padding: '1.25rem 0.75rem' }}>
      <div style={{ marginBottom: '1.5rem', paddingLeft: '0.75rem' }}>
        <p style={{ fontSize: '0.7rem', color: 'var(--text-dim)', textTransform: 'uppercase', letterSpacing: '0.08em', fontWeight: 600 }}>
          {role} PANEL
        </p>
      </div>

      <nav style={{ display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
        {role === 'OWNER' && (
          <>
            <NavLink to="/dashboard" className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}>
              <LayoutDashboard size={18} /> Overview
            </NavLink>
            <NavLink to="/instruments" className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}>
              <Scale size={18} /> My Instruments
            </NavLink>
            <NavLink to="/instruments/new" className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}>
              <PlusCircle size={18} /> Register Scale (AI OCR)
            </NavLink>
            <NavLink to="/applications" className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}>
              <FileText size={18} /> Applications
            </NavLink>
            <NavLink to="/applications/new" className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}>
              <PlusCircle size={18} /> New Verification
            </NavLink>
          </>
        )}

        {role === 'OFFICER' && (
          <>
            <NavLink to="/officer/dashboard" className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}>
              <LayoutDashboard size={18} /> Officer Workstation
            </NavLink>
            <NavLink to="/officer/applications" className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}>
              <FileText size={18} /> Inspection Queue
            </NavLink>
          </>
        )}

        {role === 'ADMIN' && (
          <>
            <NavLink to="/admin/dashboard" className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}>
              <LayoutDashboard size={18} /> Master Admin
            </NavLink>
            <NavLink to="/admin/certificates" className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}>
              <CheckCircle2 size={18} /> Certificates & Revocation
            </NavLink>
          </>
        )}
      </nav>

      <style>{`
        .sidebar-link {
          display: flex;
          align-items: center;
          gap: 0.75rem;
          padding: 0.75rem 1rem;
          color: var(--text-muted);
          text-decoration: none;
          font-size: 0.9rem;
          font-weight: 500;
          border-radius: var(--radius-sm);
          transition: all 0.2s ease;
        }
        .sidebar-link:hover {
          background: rgba(30, 41, 59, 0.6);
          color: var(--text-main);
        }
        .sidebar-link.active {
          background: linear-gradient(90deg, rgba(6, 182, 212, 0.15) 0%, transparent 100%);
          color: var(--primary);
          border-left: 3px solid var(--primary);
          font-weight: 600;
        }
      `}</style>
    </aside>
  );
};

export default Sidebar;
