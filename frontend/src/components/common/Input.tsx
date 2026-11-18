import React, { forwardRef } from 'react';
import { cn } from '../../utils/cn';

export interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  icon?: React.ReactNode;
  hint?: string;
}

export const Input = forwardRef<HTMLInputElement, InputProps>(
  ({ label, error, icon, hint, className, id, ...props }, ref) => {
    const inputId = id || props.name || Math.random().toString(36).substring(2, 9);

    return (
      <div className="w-full space-y-1.5">
        {label && (
          <label htmlFor={inputId} className="block text-xs font-semibold text-neutral-700 tracking-tight">
            {label}
            {props.required && <span className="text-rose-500 ml-1">*</span>}
          </label>
        )}
        <div className="relative">
          {icon && (
            <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-neutral-400">
              {icon}
            </div>
          )}
          <input
            id={inputId}
            ref={ref}
            className={cn(
              'w-full bg-[#FAFAFC] text-black text-sm rounded-2xl border border-neutral-200 px-4 py-2.5 transition-all duration-150 placeholder:text-neutral-400',
              'focus:bg-white focus:outline-none focus:ring-2 focus:ring-samsung-blue/20 focus:border-samsung-blue',
              icon && 'pl-10',
              error && 'border-rose-300 bg-rose-50/30 focus:border-rose-500 focus:ring-rose-200',
              className
            )}
            {...props}
          />
        </div>
        {error && <p className="text-xs font-medium text-rose-600 tracking-tight">{error}</p>}
        {hint && !error && <p className="text-xs text-neutral-400 tracking-tight">{hint}</p>}
      </div>
    );
  }
);

Input.displayName = 'Input';
