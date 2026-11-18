import React from 'react';
import { cn } from '../../utils/cn';

export interface LoadingSkeletonProps {
  className?: string;
  count?: number;
}

export const Skeleton: React.FC<{ className?: string }> = ({ className }) => {
  return (
    <div
      className={cn('animate-pulse bg-neutral-200/70 rounded-2xl', className)}
    />
  );
};

export const CardSkeleton: React.FC = () => {
  return (
    <div className="bg-white rounded-3xl p-6 border border-neutral-100 shadow-samsung-sm space-y-4 animate-pulse">
      <div className="flex items-center justify-between">
        <div className="w-10 h-10 rounded-full bg-neutral-200/80" />
        <div className="w-16 h-5 rounded-full bg-neutral-200/80" />
      </div>
      <div className="space-y-2">
        <div className="w-24 h-4 rounded-md bg-neutral-200/80" />
        <div className="w-36 h-8 rounded-lg bg-neutral-200/80" />
      </div>
      <div className="w-48 h-3 rounded-md bg-neutral-200/80" />
    </div>
  );
};

export const TableSkeleton: React.FC<{ rows?: number }> = ({ rows = 5 }) => {
  return (
    <div className="w-full space-y-3 animate-pulse p-4">
      {Array.from({ length: rows }).map((_, i) => (
        <div key={i} className="flex items-center space-x-4 py-3">
          <div className="w-10 h-10 rounded-full bg-neutral-200/70 flex-shrink-0" />
          <div className="flex-1 space-y-2">
            <div className="h-4 bg-neutral-200/70 rounded w-1/3" />
            <div className="h-3 bg-neutral-200/70 rounded w-1/4" />
          </div>
          <div className="h-6 w-20 bg-neutral-200/70 rounded-full" />
        </div>
      ))}
    </div>
  );
};
