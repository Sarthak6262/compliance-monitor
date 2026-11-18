import React from 'react';
import { ChevronLeft, ChevronRight } from 'lucide-react';
import { Button } from './Button';
import { PaginationMeta } from '../../types/api.types';

export interface PaginationProps {
  meta: PaginationMeta;
  onPageChange: (newPage: number) => void;
}

export const Pagination: React.FC<PaginationProps> = ({ meta, onPageChange }) => {
  const { page, total_pages, total, per_page } = meta;

  if (total <= per_page && page === 1) return null;

  const start = Math.min((page - 1) * per_page + 1, total);
  const end = Math.min(page * per_page, total);

  return (
    <div className="flex flex-col sm:flex-row items-center justify-between px-6 py-4 bg-white border-t border-neutral-100 gap-3">
      <div className="text-xs text-neutral-500 font-medium">
        Showing <span className="font-semibold text-black">{start}</span> to{' '}
        <span className="font-semibold text-black">{end}</span> of{' '}
        <span className="font-semibold text-black">{total}</span> entries
      </div>

      <div className="flex items-center gap-2">
        <Button
          variant="secondary"
          size="sm"
          disabled={!meta.has_prev}
          onClick={() => onPageChange(page - 1)}
          icon={<ChevronLeft className="w-4 h-4" />}
        >
          Previous
        </Button>

        <span className="px-3 text-xs font-semibold text-neutral-700">
          Page {page} of {total_pages || 1}
        </span>

        <Button
          variant="secondary"
          size="sm"
          disabled={!meta.has_next}
          onClick={() => onPageChange(page + 1)}
          icon={<ChevronRight className="w-4 h-4" />}
        >
          Next
        </Button>
      </div>
    </div>
  );
};
