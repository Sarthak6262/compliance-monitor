import React from 'react';
import { cn } from '../../utils/cn';
import { Loader2 } from 'lucide-react';

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'blue' | 'secondary' | 'danger' | 'ghost' | 'outline';
  size?: 'sm' | 'md' | 'lg';
  isLoading?: boolean;
  icon?: React.ReactNode;
}

export const Button: React.FC<ButtonProps> = ({
  children,
  className,
  variant = 'primary',
  size = 'md',
  isLoading = false,
  icon,
  disabled,
  ...props
}) => {
  const baseStyles =
    'inline-flex items-center justify-center font-semibold rounded-full transition-all duration-150 active:scale-[0.98] disabled:opacity-50 disabled:pointer-events-none disabled:active:scale-100 gap-2';

  const sizeStyles = {
    sm: 'text-xs px-3.5 py-1.5 h-8',
    md: 'text-sm px-5 py-2.5 h-10',
    lg: 'text-base px-6 py-3 h-12',
  };

  const variantStyles = {
    primary: 'bg-black text-white hover:bg-neutral-800 shadow-sm',
    blue: 'bg-samsung-blue text-white hover:bg-samsung-blue-hover shadow-sm',
    secondary: 'bg-samsung-surface text-black hover:bg-neutral-200/70',
    outline: 'bg-white text-black border border-neutral-300 hover:bg-neutral-50',
    danger: 'bg-rose-600 text-white hover:bg-rose-700 shadow-sm',
    ghost: 'bg-transparent text-neutral-700 hover:bg-neutral-100',
  };

  return (
    <button
      className={cn(baseStyles, sizeStyles[size], variantStyles[variant], className)}
      disabled={disabled || isLoading}
      {...props}
    >
      {isLoading ? (
        <>
          <Loader2 className="w-4 h-4 animate-spin" />
          <span>Processing...</span>
        </>
      ) : (
        <>
          {icon && <span className="flex-shrink-0">{icon}</span>}
          {children}
        </>
      )}
    </button>
  );
};
