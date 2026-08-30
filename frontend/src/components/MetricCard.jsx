import React from 'react';

export const MetricCard = ({ title, value, icon: Icon, color = 'cyan', subtitle }) => {
  const colorMap = {
    cyan: { border: 'rgba(6, 182, 212, 0.3)', bg: 'rgba(6, 182, 212, 0.1)', text: '#22d3ee' },
    emerald: { border: 'rgba(16, 185, 129, 0.3)', bg: 'rgba(16, 185, 129, 0.1)', text: '#34d399' },
    amber: { border: 'rgba(245, 158, 11, 0.3)', bg: 'rgba(245, 158, 11, 0.1)', text: '#fbbf24' },
    violet: { border: 'rgba(139, 92, 246, 0.3)', bg: 'rgba(139, 92, 246, 0.1)', text: '#c084fc' },
  };

  const style = colorMap[color] || colorMap.cyan;

  return (
    <div className="glass-panel" style={{ padding: '1.25rem', borderLeft: `4px solid ${style.text}` }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <div>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em', fontWeight: 600 }}>
            {title}
          </p>
          <h2 style={{ fontSize: '2rem', marginTop: '0.2rem', color: 'var(--text-main)' }}>
            {value}
          </h2>
          {subtitle && <p style={{ fontSize: '0.75rem', color: 'var(--text-dim)', marginTop: '0.25rem' }}>{subtitle}</p>}
        </div>
        {Icon && (
          <div style={{ padding: '0.75rem', borderRadius: '12px', background: style.bg, color: style.text, border: `1px solid ${style.border}` }}>
            <Icon size={24} />
          </div>
        )}
      </div>
    </div>
  );
};

export default MetricCard;
