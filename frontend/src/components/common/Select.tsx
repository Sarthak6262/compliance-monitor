import React, { forwardRef } from 'react';
import { cn } from '../../utils/cn';
import { ChevronDown } from 'lucide-react';

export interface SelectOption {
  label: string;
  value: string | number;
}

export interface SelectProps extends React.SelectHTMLAttributes<HTMLSelectElement> {
  label?: string;
  error?: string;
  options: SelectOption[];
  hint?: string;
}

export const Select = forwardRef<HTMLSelectElement, SelectProps>(
  ({ label, error, options, hint, className, id, ...props }, ref) => {
    const selectId = id || props.name || Math.random().toString(36).substring(2, 9);

    return (
      <div className="w-full space-y-1.5">
        {label && (
          <label htmlFor={selectId} className="block text-xs font-semibold text-neutral-700 tracking-tight">
            {label}
            {props.required && <span className="text-rose-500 ml-1">*</span>}
          </label>
        )}
        <div className="relative">
          <select
            id={selectId}
            ref={ref}
            className={cn(
              'w-full bg-[#FAFAFC] text-black text-sm rounded-2xl border border-neutral-200 pl-4 pr-10 py-2.5 transition-all duration-150 appearance-none cursor-pointer',
              'focus:bg-white focus:outline-none focus:ring-2 focus:ring-samsung-blue/20 focus:border-samsung-blue',
              error && 'border-rose-300 bg-rose-50/30 focus:border-rose-500 focus:ring-rose-200',
              className
            )}
            {...props}
          >
            {options.map((opt) => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </select>
          <div className="absolute inset-y-0 right-0 pr-3.5 flex items-center pointer-events-none text-neutral-400">
            <ChevronDown className="w-4 h-4" />
          </div>
        </div>
        {error && <p className="text-xs font-medium text-rose-600 tracking-tight">{error}</p>}
        {hint && !error && <p className="text-xs text-neutral-400 tracking-tight">{hint}</p>}
      </div>
    );
  }
);

Select.displayName = 'Select';
