import React from 'react';

export const StatusBadge = ({ status }) => {
  if (!status) return null;
  const upper = status.toUpperCase();

  let className = 'badge badge-pending';

  if (['SUBMITTED'].includes(upper)) className = 'badge badge-submitted';
  else if (['ASSIGNED'].includes(upper)) className = 'badge badge-assigned';
  else if (['INSPECTION_PENDING', 'IN_PROGRESS', 'PENDING'].includes(upper)) className = 'badge badge-pending';
  else if (['VALIDATED', 'ACTIVE', 'PASS', 'SUCCESS'].includes(upper)) className = 'badge badge-validated';
  else if (['CERTIFIED'].includes(upper)) className = 'badge badge-certified';
  else if (['REJECTED', 'REVOKED', 'FAIL', 'INVALID', 'EXPIRED'].includes(upper)) className = 'badge badge-rejected';

  return <span className={className}>{upper.replace('_', ' ')}</span>;
};

export default StatusBadge;
