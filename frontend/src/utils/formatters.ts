export function formatDate(dateString?: string | null): string {
  if (!dateString) return '—';
  try {
    const d = new Date(dateString);
    if (isNaN(d.getTime())) return dateString;
    return new Intl.DateTimeFormat('en-IN', {
      day: 'numeric',
      month: 'short',
      year: 'numeric'
    }).format(d);
  } catch {
    return dateString;
  }
}

export function formatDateTime(dateString?: string | null): string {
  if (!dateString) return '—';
  try {
    const d = new Date(dateString);
    if (isNaN(d.getTime())) return dateString;
    return new Intl.DateTimeFormat('en-IN', {
      day: 'numeric',
      month: 'short',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    }).format(d);
  } catch {
    return dateString;
  }
}

export function formatFileSize(bytes: number): string {
  if (!bytes || bytes === 0) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return `${parseFloat((bytes / Math.pow(k, i)).toFixed(1))} ${sizes[i]}`;
}

export function getComplianceTierColor(tier?: string | null): {
  bg: string;
  text: string;
  border: string;
  pillBg: string;
} {
  switch (tier) {
    case 'Fully Compliant':
      return {
        bg: 'bg-emerald-50',
        text: 'text-emerald-700',
        border: 'border-emerald-200',
        pillBg: 'bg-emerald-500'
      };
    case 'Partially Compliant':
      return {
        bg: 'bg-amber-50',
        text: 'text-amber-700',
        border: 'border-amber-200',
        pillBg: 'bg-amber-500'
      };
    case 'High Risk':
      return {
        bg: 'bg-rose-50',
        text: 'text-rose-700',
        border: 'border-rose-200',
        pillBg: 'bg-rose-500'
      };
    default:
      return {
        bg: 'bg-neutral-50',
        text: 'text-neutral-600',
        border: 'border-neutral-200',
        pillBg: 'bg-neutral-400'
      };
  }
}

export function getComplianceScoreBadge(score?: number | null): {
  label: string;
  className: string;
} {
  const num = score ?? 0;
  if (num >= 90) {
    return {
      label: `${num}% Compliant`,
      className: 'bg-emerald-50 text-emerald-700 border border-emerald-200'
    };
  }
  if (num >= 70) {
    return {
      label: `${num}% Partial`,
      className: 'bg-amber-50 text-amber-700 border border-amber-200'
    };
  }
  return {
    label: `${num}% High Risk`,
    className: 'bg-rose-50 text-rose-700 border border-rose-200'
  };
}

export function getVerificationStatusBadge(status?: string): {
  label: string;
  className: string;
} {
  switch (status) {
    case 'VERIFIED':
      return {
        label: 'Verified',
        className: 'bg-emerald-50 text-emerald-700 border border-emerald-200'
      };
    case 'UNDER_REVIEW':
      return {
        label: 'Under Review',
        className: 'bg-amber-50 text-amber-700 border border-amber-200'
      };
    case 'SUBMITTED':
      return {
        label: 'Submitted',
        className: 'bg-blue-50 text-blue-700 border border-blue-200'
      };
    case 'REJECTED':
      return {
        label: 'Rejected',
        className: 'bg-rose-50 text-rose-700 border border-rose-200'
      };
    case 'EXPIRED':
      return {
        label: 'Expired',
        className: 'bg-neutral-100 text-neutral-800 border border-neutral-300'
      };
    case 'NOT_SUBMITTED':
      return {
        label: 'Not Submitted',
        className: 'bg-gray-100 text-gray-600 border border-gray-200'
      };
    default:
      return {
        label: status || 'Unknown',
        className: 'bg-gray-50 text-gray-600 border border-gray-200'
      };
  }
}
