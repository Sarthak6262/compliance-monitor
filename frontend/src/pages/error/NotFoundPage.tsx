import React from 'react';
import { Link } from 'react-router-dom';
import { Button } from '../../components/common/Button';
import { FileQuestion, ArrowLeft } from 'lucide-react';

export const NotFoundPage: React.FC = () => {
  return (
    <div className="min-h-screen bg-[#F8F9FA] flex flex-col items-center justify-center p-6 text-center">
      <div className="w-20 h-20 rounded-full bg-neutral-100 flex items-center justify-center text-neutral-400 mb-6">
        <FileQuestion className="w-10 h-10" />
      </div>
      <h1 className="text-4xl font-extrabold text-black tracking-tight mb-2">404</h1>
      <h2 className="text-xl font-bold text-neutral-800 tracking-tight mb-3">
        Page Not Found
      </h2>
      <p className="text-sm text-neutral-500 max-w-md mb-8 leading-relaxed">
        The requested resource or page does not exist or may have been moved.
      </p>
      <Link to="/dashboard">
        <Button variant="primary" icon={<ArrowLeft className="w-4 h-4" />}>
          Back to Dashboard
        </Button>
      </Link>
    </div>
  );
};
