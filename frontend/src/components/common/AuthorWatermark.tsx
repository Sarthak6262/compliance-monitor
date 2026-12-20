import React from 'react';
import { Mail, User } from 'lucide-react';

export interface AuthorWatermarkProps {
  className?: string;
}

export const AuthorWatermark: React.FC<AuthorWatermarkProps> = ({ className = '' }) => {
  return (
    <div
      className={`inline-flex flex-wrap items-center justify-center gap-x-3 gap-y-1 px-4 py-1.5 rounded-full bg-white/90 border border-neutral-200/80 shadow-sm text-[11px] text-neutral-600 font-medium ${className}`}
    >
      <span className="inline-flex items-center gap-1.5 font-bold text-black">
        <User className="w-3 h-3 text-samsung-blue" />
        Sarthak Wakchaure
      </span>
      <span className="text-neutral-300 hidden sm:inline">|</span>
      <a
        href="mailto:sarthakwakchaure2058@gmail.com"
        className="inline-flex items-center gap-1.5 font-mono text-neutral-500 hover:text-samsung-blue transition-colors"
      >
        <Mail className="w-3 h-3 text-samsung-blue" />
        sarthakwakchaure2058@gmail.com
      </a>
    </div>
  );
};
