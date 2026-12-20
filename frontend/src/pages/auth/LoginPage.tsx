import React, { useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { ShieldCheck, Lock, User, AlertCircle, Code2, ExternalLink } from 'lucide-react';
import { Button } from '../../components/common/Button';
import { Input } from '../../components/common/Input';
import { AuthorWatermark } from '../../components/common/AuthorWatermark';
import { toast } from 'sonner';

export const LoginPage: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const { login } = useAuth();

  const [username, setUsername] = useState('admin');
  const [password, setPassword] = useState('AdminPassword123!');
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!username.trim() || !password.trim()) {
      setError('Please provide both username and password.');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      await login({ username, password });
      toast.success('Authentication successful. Welcome back!');
      navigate('/dashboard', { replace: true });
    } catch (err: any) {
      setError(err.message || 'Invalid credentials. Please verify your login details.');
      toast.error('Authentication failed.');
    } finally {
      setLoading(false);
    }
  };

  const fillQuickCredentials = (role: 'ADMIN' | 'HR') => {
    if (role === 'ADMIN') {
      setUsername('admin');
      setPassword('AdminPassword123!');
    } else {
      setUsername('hr_officer');
      setPassword('HROfficer123!');
    }
    setError(null);
  };

  return (
    <div className="min-h-screen bg-[#F8F9FA] flex flex-col justify-center items-center px-4 py-12">
      <div className="w-full max-w-md">
        {/* Top Project Link */}
        <div className="flex justify-center mb-5">
          <a
            href="https://github.com/Sarthak6262/compliance-monitor"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-full bg-white hover:bg-neutral-100 text-black text-xs font-bold border border-neutral-200/80 shadow-sm transition-colors"
          >
            <Code2 className="w-3.5 h-3.5 text-samsung-blue" />
            <span>GitHub: Sarthak6262/compliance-monitor</span>
            <ExternalLink className="w-3 h-3 text-neutral-400" />
          </a>
        </div>

        {/* Brand Header */}
        <div className="text-center mb-8">
          <div className="w-14 h-14 rounded-3xl bg-black text-white flex items-center justify-center mx-auto mb-4 shadow-samsung">
            <ShieldCheck className="w-8 h-8 text-samsung-blue" />
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-black tracking-tight">
            Compliance Management
          </h1>
          <p className="text-xs text-neutral-500 font-semibold uppercase tracking-wider mt-1.5">
            Enterprise Document Verification Portal
          </p>
        </div>

        {/* Login Card */}
        <div className="samsung-card p-8 sm:p-10">
          <form onSubmit={handleSubmit} className="space-y-5">
            {error && (
              <div className="p-3.5 rounded-2xl bg-rose-50 border border-rose-200 text-rose-700 text-xs font-semibold flex items-center gap-2.5">
                <AlertCircle className="w-4 h-4 flex-shrink-0" />
                <span>{error}</span>
              </div>
            )}

            <Input
              label="Username or Email"
              type="text"
              placeholder="e.g. admin or employee@org.com"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              icon={<User className="w-4 h-4" />}
              required
            />

            <Input
              label="Password"
              type="password"
              placeholder="Enter your account password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              icon={<Lock className="w-4 h-4" />}
              required
            />

            <Button
              type="submit"
              variant="primary"
              size="lg"
              className="w-full mt-2"
              isLoading={loading}
            >
              Sign In to Portal
            </Button>
          </form>

          {/* Quick Demo Credentials */}
          <div className="mt-8 pt-6 border-t border-neutral-100 text-center">
            <p className="text-[11px] font-bold text-neutral-400 uppercase tracking-wider mb-3">
              One-Click Role Autofill
            </p>
            <div className="flex items-center justify-center gap-2.5">
              <button
                type="button"
                onClick={() => fillQuickCredentials('ADMIN')}
                className="px-3.5 py-1.5 rounded-full bg-samsung-surface hover:bg-neutral-200/80 text-black text-xs font-bold border border-neutral-200 transition-all"
              >
                Admin (Full Access)
              </button>
              <button
                type="button"
                onClick={() => fillQuickCredentials('HR')}
                className="px-3.5 py-1.5 rounded-full bg-samsung-surface hover:bg-neutral-200/80 text-black text-xs font-bold border border-neutral-200 transition-all"
              >
                HR Officer
              </button>
            </div>
          </div>
        </div>

        {/* Security Note Footer */}
        <p className="text-center text-[11px] text-neutral-400 font-medium mt-6">
          Protected by Enterprise Role-Based Access Control & JWT Encryption
        </p>

        {/* Author Credit Watermark */}
        <div className="mt-4 flex justify-center">
          <AuthorWatermark />
        </div>
      </div>
    </div>
  );
};
