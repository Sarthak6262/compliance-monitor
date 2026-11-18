import React, { useState, useEffect } from 'react';
import {
  Sliders,
  Activity,
  LogOut,
  CheckCircle2
} from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { Button } from '../../components/common/Button';
import { apiClient } from '../../services/api.client';
import { toast } from 'sonner';

export const SettingsPage: React.FC = () => {
  const { user, logout } = useAuth();

  const [healthStatus, setHealthStatus] = useState<any>(null);
  const [testingHealth, setTestingHealth] = useState(false);

  const checkHealth = async () => {
    try {
      setTestingHealth(true);
      const res = await apiClient.get('/health');
      setHealthStatus(res.data.data);
      toast.success('System is operational and responsive.');
    } catch (err: any) {
      toast.error('Health check failed: ' + (err.message || 'Server error'));
    } finally {
      setTestingHealth(false);
    }
  };

  useEffect(() => {
    checkHealth();
  }, []);

  return (
    <div className="space-y-8 max-w-4xl mx-auto">
      {/* Top Banner */}
      <div>
        <span className="text-xs font-bold tracking-widest uppercase text-samsung-blue">
          System & Administration
        </span>
        <h1 className="text-3xl font-extrabold text-samsung-black tracking-tight mt-1">
          Settings & Compliance Rules
        </h1>
        <p className="text-sm text-samsung-grey mt-1">
          Review system configuration, active user credentials, and corporate compliance policies.
        </p>
      </div>

      {/* User Profile Card */}
      <div className="bg-white p-8 rounded-3xl border border-gray-100 shadow-sm space-y-6">
        <div className="flex items-center gap-4">
          <div className="w-16 h-16 rounded-full bg-samsung-surface flex items-center justify-center font-extrabold text-xl text-samsung-black border border-gray-200">
            {user ? user.username.slice(0, 2).toUpperCase() : 'U'}
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-xl font-extrabold text-samsung-black">
                {user ? user.username : 'Current User'}
              </h2>
              <span className="px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider bg-samsung-surface text-samsung-black border border-gray-200">
                {user?.role}
              </span>
            </div>
            <p className="text-xs text-samsung-grey mt-0.5 font-mono">{user?.email}</p>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 pt-4 border-t border-gray-100 text-xs">
          <div>
            <p className="font-semibold text-samsung-grey">Username</p>
            <p className="font-mono font-bold text-samsung-black mt-1">@{user?.username}</p>
          </div>
          <div>
            <p className="font-semibold text-samsung-grey">Role Level</p>
            <p className="font-bold text-samsung-black mt-1">
              {user?.role === 'ADMIN' ? 'Full Administrator Access' : 'HR Officer Operations'}
            </p>
          </div>
          <div>
            <p className="font-semibold text-samsung-grey">Session Token</p>
            <p className="font-mono text-emerald-600 font-bold mt-1">Active (JWT Bearer)</p>
          </div>
        </div>
      </div>

      {/* Corporate Compliance Rule Thresholds */}
      <div className="bg-white p-8 rounded-3xl border border-gray-100 shadow-sm space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="font-extrabold text-lg text-samsung-black">
              System Compliance Thresholds
            </h3>
            <p className="text-xs text-samsung-grey mt-0.5">
              Configured enterprise thresholds for compliance evaluations and alerts
            </p>
          </div>
          <Sliders className="w-5 h-5 text-samsung-grey" />
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="p-4 rounded-2xl bg-samsung-surface border border-gray-100 space-y-1">
            <span className="text-[11px] font-bold uppercase tracking-wider text-samsung-grey">
              Fully Compliant Threshold
            </span>
            <p className="text-xl font-extrabold text-emerald-600">≥ 90%</p>
            <p className="text-xs text-samsung-grey">
              All mandatory documents uploaded, verified, and not expired.
            </p>
          </div>

          <div className="p-4 rounded-2xl bg-samsung-surface border border-gray-100 space-y-1">
            <span className="text-[11px] font-bold uppercase tracking-wider text-samsung-grey">
              High Risk Alert Level
            </span>
            <p className="text-xl font-extrabold text-red-600">&lt; 70%</p>
            <p className="text-xs text-samsung-grey">
              Triggered by missing mandatory documents or expired certifications.
            </p>
          </div>

          <div className="p-4 rounded-2xl bg-samsung-surface border border-gray-100 space-y-1">
            <span className="text-[11px] font-bold uppercase tracking-wider text-samsung-grey">
              Expiry Warning Window
            </span>
            <p className="text-xl font-extrabold text-amber-600">30 Calendar Days</p>
            <p className="text-xs text-samsung-grey">
              Automated notifications begin 30 days prior to document lapse.
            </p>
          </div>

          <div className="p-4 rounded-2xl bg-samsung-surface border border-gray-100 space-y-1">
            <span className="text-[11px] font-bold uppercase tracking-wider text-samsung-grey">
              Review Age Escalation
            </span>
            <p className="text-xl font-extrabold text-samsung-blue">7 Days</p>
            <p className="text-xs text-samsung-grey">
              Documents submitted without review for &gt; 7 days are flagged overdue.
            </p>
          </div>
        </div>
      </div>

      {/* Backend & Environment Health */}
      <div className="bg-white p-8 rounded-3xl border border-gray-100 shadow-sm space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="font-extrabold text-lg text-samsung-black">
              Backend Service Diagnostics
            </h3>
            <p className="text-xs text-samsung-grey mt-0.5">
              Live communication with Flask REST API service
            </p>
          </div>
          <Button
            variant="outline"
            size="sm"
            onClick={checkHealth}
            isLoading={testingHealth}
            className="rounded-full text-xs"
          >
            <Activity className="w-3.5 h-3.5 mr-1" />
            Check Health
          </Button>
        </div>

        <div className="p-4 rounded-2xl bg-gray-50 border border-gray-200 space-y-3 font-mono text-xs">
          <div className="flex justify-between items-center">
            <span className="text-samsung-grey">Service Name:</span>
            <span className="font-bold text-samsung-black">
              {healthStatus?.service || 'Enterprise Compliance Automation'}
            </span>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-samsung-grey">Health Status:</span>
            <span className="font-bold text-emerald-600 flex items-center gap-1">
              <CheckCircle2 className="w-3.5 h-3.5" />
              {healthStatus?.status || 'HEALTHY'}
            </span>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-samsung-grey">Environment:</span>
            <span className="font-bold text-samsung-black">
              {healthStatus?.environment || 'development'}
            </span>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-samsung-grey">Max Upload Limit:</span>
            <span className="font-bold text-samsung-black">16 MB (PDF, JPG, PNG)</span>
          </div>
        </div>
      </div>

      {/* Sign Out Card */}
      <div className="bg-white p-8 rounded-3xl border border-red-100 shadow-sm flex items-center justify-between">
        <div>
          <h4 className="font-bold text-base text-red-600">Terminate Session</h4>
          <p className="text-xs text-samsung-grey mt-0.5">
            Log out of your current account on this workstation.
          </p>
        </div>
        <Button
          variant="danger"
          onClick={logout}
          className="rounded-full text-xs"
        >
          <LogOut className="w-4 h-4 mr-2" />
          Sign Out
        </Button>
      </div>
    </div>
  );
};
