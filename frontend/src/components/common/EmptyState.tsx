import React from 'react';
import { LucideIcon } from 'lucide-react';
import { Button } from './Button';

export interface EmptyStateProps {
  icon: LucideIcon;
  title: string;
  description: string;
  actionLabel?: string;
  onAction?: () => void;
}

export const EmptyState: React.FC<EmptyStateProps> = ({
  icon: Icon,
  title,
  description,
  actionLabel,
  onAction,
}) => {
  return (
    <div className="py-16 px-6 text-center flex flex-col items-center justify-center">
      <div className="w-16 h-16 rounded-full bg-samsung-surface flex items-center justify-center mb-4 text-neutral-400">
        <Icon className="w-8 h-8" />
      </div>
      <h4 className="text-base font-bold text-black tracking-tight">{title}</h4>
      <p className="text-xs text-neutral-500 max-w-sm mt-1.5 mb-6 leading-relaxed">
        {description}
      </p>
      {actionLabel && onAction && (
        <Button variant="primary" size="sm" onClick={onAction}>
          {actionLabel}
        </Button>
      )}
    </div>
  );
};
