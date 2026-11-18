import React from 'react';
import { cn } from '../../utils/cn';

export interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
  variant?: 'default' | 'subtle' | 'elevated' | 'outline';
}

export const Card: React.FC<CardProps> = ({
  children,
  className,
  variant = 'default',
  ...props
}) => {
  const variantStyles = {
    default: 'bg-white rounded-3xl border border-neutral-100 shadow-samsung-sm p-6',
    subtle: 'bg-samsung-surface rounded-3xl p-6 border border-transparent',
    elevated: 'bg-white rounded-3xl border border-neutral-100 shadow-samsung p-6',
    outline: 'bg-white rounded-3xl border border-neutral-200/80 p-6',
  };

  return (
    <div className={cn(variantStyles[variant], className)} {...props}>
      {children}
    </div>
  );
};
