import React from 'react';
import { Link } from 'react-router-dom';
import { Button } from '../../components/common/Button';
import { ShieldAlert, ArrowLeft } from 'lucide-react';

export const ForbiddenPage: React.FC = () => {
  return (
    <div className="min-h-screen bg-[#F8F9FA] flex flex-col items-center justify-center p-6 text-center">
      <div className="w-20 h-20 rounded-full bg-rose-50 flex items-center justify-center text-rose-500 mb-6">
        <ShieldAlert className="w-10 h-10" />
      </div>
      <h1 className="text-4xl font-extrabold text-black tracking-tight mb-2">403</h1>
      <h2 className="text-xl font-bold text-neutral-800 tracking-tight mb-3">
        Access Restricted
      </h2>
      <p className="text-sm text-neutral-500 max-w-md mb-8 leading-relaxed">
        Your current user role lacks the required administrative permissions to access this module.
      </p>
      <Link to="/dashboard">
        <Button variant="primary" icon={<ArrowLeft className="w-4 h-4" />}>
          Back to Dashboard
        </Button>
      </Link>
    </div>
  );
};
