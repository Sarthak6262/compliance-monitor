import React, { useEffect, useState } from 'react';
import {
  Users,
  ShieldCheck,
  AlertTriangle,
  FileClock,
  FileX,
  Clock,
  RefreshCw,
  Bell,
  ArrowUpRight,
  TrendingUp,
  FileCheck2,
  Calendar
} from 'lucide-react';
import { dashboardService } from '../../services/dashboard.service';
import { complianceService } from '../../services/compliance.service';
import { notificationService } from '../../services/notification.service';
import { DashboardOverview, DepartmentMetric } from '../../types/dashboard.types';
import { Card } from '../../components/common/Card';
import { Button } from '../../components/common/Button';
import { CardSkeleton } from '../../components/common/LoadingSkeleton';
import { AuthorWatermark } from '../../components/common/AuthorWatermark';
import { toast } from 'sonner';
import { Link } from 'react-router-dom';
import {
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Tooltip,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid
} from 'recharts';

export const DashboardPage: React.FC = () => {
  const [overview, setOverview] = useState<DashboardOverview | null>(null);
  const [departments, setDepartments] = useState<DepartmentMetric[]>([]);
  const [loading, setLoading] = useState(true);
  const [recalculating, setRecalculating] = useState(false);
  const [sendingReminders, setSendingReminders] = useState(false);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      const [overviewData, deptData] = await Promise.all([
        dashboardService.getOverview(),
        dashboardService.getDepartments(),
      ]);
      setOverview(overviewData);
      setDepartments(deptData);
    } catch (err: any) {
      toast.error(err.message || 'Failed to load executive dashboard data.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const handleRecalculate = async () => {
    try {
      setRecalculating(true);
      const res = await complianceService.recalculateAll();
      toast.success(`Compliance recalculated for ${res.evaluated_employees} active employees.`);
      await fetchDashboardData();
    } catch (err: any) {
      toast.error(err.message || 'Failed to recalculate compliance.');
    } finally {
      setRecalculating(false);
    }
  };

  const handleTriggerReminders = async () => {
    try {
      setSendingReminders(true);
      const res = await notificationService.triggerReminderSweep();
      toast.success(`Reminder sweep complete: ${res.total_generated} new alerts generated.`);
      await fetchDashboardData();
    } catch (err: any) {
      toast.error(err.message || 'Failed to trigger reminder sweep.');
    } finally {
      setSendingReminders(false);
    }
  };

  // Pie chart data
  const pieData = [
    { name: 'Fully Compliant', value: overview?.fully_compliant_employees || 0, color: '#10B981' },
    { name: 'Partially Compliant', value: overview?.partially_compliant_employees || 0, color: '#F59E0B' },
    { name: 'High Risk', value: overview?.high_risk_employees || 0, color: '#EF4444' },
  ].filter((d) => d.value > 0);

  return (
    <div className="space-y-8 animate-in fade-in duration-300">
      {/* Top Banner & Quick Controls */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl sm:text-3xl font-extrabold text-black tracking-tight">
            Compliance Intelligence
          </h2>
          <p className="text-xs text-neutral-500 font-semibold tracking-wide uppercase mt-1">
            Real-Time Enterprise HR Metrics & Risk Assessment
          </p>
        </div>

        <div className="flex items-center gap-2.5">
          <Button
            variant="secondary"
            size="sm"
            onClick={handleTriggerReminders}
            isLoading={sendingReminders}
            icon={<Bell className="w-3.5 h-3.5" />}
          >
            Trigger Reminders
          </Button>

          <Button
            variant="primary"
            size="sm"
            onClick={handleRecalculate}
            isLoading={recalculating}
            icon={<RefreshCw className="w-3.5 h-3.5" />}
          >
            Recalculate All
          </Button>
        </div>
      </div>

      {/* KPI Metric Cards */}
      {loading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {Array.from({ length: 4 }).map((_, i) => (
            <CardSkeleton key={i} />
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {/* Total Employees */}
          <Card className="samsung-card flex flex-col justify-between">
            <div className="flex items-center justify-between mb-3">
              <span className="text-xs font-bold text-neutral-500 uppercase tracking-wider">
                Total Workforce
              </span>
              <div className="w-10 h-10 rounded-full bg-neutral-100 flex items-center justify-center text-black">
                <Users className="w-5 h-5" />
              </div>
            </div>
            <div>
              <span className="text-3xl font-extrabold text-black tracking-tight">
                {overview?.total_employees || 0}
              </span>
              <p className="text-xs text-neutral-500 mt-1 font-medium">Active registered personnel</p>
            </div>
          </Card>

          {/* Average Compliance Score */}
          <Card className="samsung-card flex flex-col justify-between">
            <div className="flex items-center justify-between mb-3">
              <span className="text-xs font-bold text-neutral-500 uppercase tracking-wider">
                Org Compliance Score
              </span>
              <div className="w-10 h-10 rounded-full bg-emerald-50 text-emerald-600 flex items-center justify-center">
                <ShieldCheck className="w-5 h-5" />
              </div>
            </div>
            <div>
              <div className="flex items-baseline gap-2">
                <span className="text-3xl font-extrabold text-black tracking-tight">
                  {overview?.average_compliance_score || 0}%
                </span>
                <span className="text-xs font-bold text-emerald-600 flex items-center">
                  <TrendingUp className="w-3 h-3 mr-0.5" /> Healthy
                </span>
              </div>
              <p className="text-xs text-neutral-500 mt-1 font-medium">Verified mandatory docs ratio</p>
            </div>
          </Card>

          {/* Pending Verification */}
          <Link to="/verification" className="block group">
            <Card className="samsung-card flex flex-col justify-between transition-all group-hover:border-samsung-blue group-hover:shadow-samsung">
              <div className="flex items-center justify-between mb-3">
                <span className="text-xs font-bold text-neutral-500 uppercase tracking-wider">
                  Pending Verification
                </span>
                <div className="w-10 h-10 rounded-full bg-amber-50 text-amber-600 flex items-center justify-center">
                  <FileClock className="w-5 h-5" />
                </div>
              </div>
              <div>
                <span className="text-3xl font-extrabold text-black tracking-tight">
                  {overview?.pending_verification || 0}
                </span>
                <p className="text-xs text-amber-600 mt-1 font-semibold flex items-center">
                  Needs HR review <ArrowUpRight className="w-3.5 h-3.5 ml-1" />
                </p>
              </div>
            </Card>
          </Link>

          {/* High Risk Employees */}
          <Link to="/compliance" className="block group">
            <Card className="samsung-card flex flex-col justify-between transition-all group-hover:border-rose-400 group-hover:shadow-samsung">
              <div className="flex items-center justify-between mb-3">
                <span className="text-xs font-bold text-neutral-500 uppercase tracking-wider">
                  High Risk Staff
                </span>
                <div className="w-10 h-10 rounded-full bg-rose-50 text-rose-600 flex items-center justify-center">
                  <AlertTriangle className="w-5 h-5" />
                </div>
              </div>
              <div>
                <span className="text-3xl font-extrabold text-rose-600 tracking-tight">
                  {overview?.high_risk_employees || 0}
                </span>
                <p className="text-xs text-neutral-500 mt-1 font-medium">Compliance score below 70%</p>
              </div>
            </Card>
          </Link>
        </div>
      )}

      {/* Secondary Quick Metric Counters */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-5">
        <Link to="/compliance" className="block">
          <div className="samsung-card p-5 flex items-center justify-between hover:border-neutral-300 transition-all">
            <div className="flex items-center gap-3.5">
              <div className="w-10 h-10 rounded-full bg-neutral-100 flex items-center justify-center text-neutral-700">
                <FileX className="w-5 h-5" />
              </div>
              <div>
                <p className="text-xs font-bold text-neutral-500 uppercase">Missing Documents</p>
                <h4 className="text-xl font-bold text-black">{overview?.missing_documents || 0}</h4>
              </div>
            </div>
            <ArrowUpRight className="w-4 h-4 text-neutral-400" />
          </div>
        </Link>

        <Link to="/expiry" className="block">
          <div className="samsung-card p-5 flex items-center justify-between hover:border-neutral-300 transition-all">
            <div className="flex items-center gap-3.5">
              <div className="w-10 h-10 rounded-full bg-rose-50 flex items-center justify-center text-rose-600">
                <Clock className="w-5 h-5" />
              </div>
              <div>
                <p className="text-xs font-bold text-neutral-500 uppercase">Expired Documents</p>
                <h4 className="text-xl font-bold text-black">{overview?.expired_documents || 0}</h4>
              </div>
            </div>
            <ArrowUpRight className="w-4 h-4 text-neutral-400" />
          </div>
        </Link>

        <Link to="/expiry" className="block">
          <div className="samsung-card p-5 flex items-center justify-between hover:border-neutral-300 transition-all">
            <div className="flex items-center gap-3.5">
              <div className="w-10 h-10 rounded-full bg-amber-50 flex items-center justify-center text-amber-600">
                <Calendar className="w-5 h-5" />
              </div>
              <div>
                <p className="text-xs font-bold text-neutral-500 uppercase">Expiring &lt; 30 Days</p>
                <h4 className="text-xl font-bold text-black">{overview?.expiring_documents || 0}</h4>
              </div>
            </div>
            <ArrowUpRight className="w-4 h-4 text-neutral-400" />
          </div>
        </Link>
      </div>

      {/* Visual Analytics Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Compliance Distribution Pie Chart */}
        <Card className="samsung-card lg:col-span-1 flex flex-col justify-between">
          <div>
            <h3 className="text-base font-bold text-black tracking-tight">
              Compliance Distribution
            </h3>
            <p className="text-xs text-neutral-500 mt-0.5">
              Workforce segmentation by compliance tier
            </p>
          </div>

          <div className="h-64 my-4 flex items-center justify-center">
            {pieData.length === 0 ? (
              <p className="text-xs text-neutral-400 font-medium">No employee data recorded yet.</p>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={pieData}
                    cx="50%"
                    cy="50%"
                    innerRadius={65}
                    outerRadius={90}
                    paddingAngle={4}
                    dataKey="value"
                  >
                    {pieData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#FFFFFF',
                      borderRadius: '1rem',
                      border: '1px solid #E5E7EB',
                      boxShadow: '0 8px 24px -4px rgba(0, 0, 0, 0.08)',
                      fontSize: '12px',
                    }}
                  />
                </PieChart>
              </ResponsiveContainer>
            )}
          </div>

          <div className="space-y-2 pt-2 border-t border-neutral-100">
            <div className="flex items-center justify-between text-xs">
              <span className="flex items-center gap-2 font-medium text-neutral-700">
                <span className="w-2.5 h-2.5 rounded-full bg-emerald-500" /> Fully Compliant (&ge; 90%)
              </span>
              <span className="font-bold text-black">{overview?.fully_compliant_employees || 0}</span>
            </div>
            <div className="flex items-center justify-between text-xs">
              <span className="flex items-center gap-2 font-medium text-neutral-700">
                <span className="w-2.5 h-2.5 rounded-full bg-amber-500" /> Partially Compliant (70–89%)
              </span>
              <span className="font-bold text-black">{overview?.partially_compliant_employees || 0}</span>
            </div>
            <div className="flex items-center justify-between text-xs">
              <span className="flex items-center gap-2 font-medium text-neutral-700">
                <span className="w-2.5 h-2.5 rounded-full bg-rose-500" /> High Risk (&lt; 70%)
              </span>
              <span className="font-bold text-black">{overview?.high_risk_employees || 0}</span>
            </div>
          </div>
        </Card>

        {/* Department Compliance Bar Chart */}
        <Card className="samsung-card lg:col-span-2 flex flex-col justify-between">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-base font-bold text-black tracking-tight">
                Department Compliance Averages
              </h3>
              <p className="text-xs text-neutral-500 mt-0.5">
                Average compliance scores calculated across departments
              </p>
            </div>
            <Link to="/reports">
              <Button variant="secondary" size="sm">
                View Full Breakdown
              </Button>
            </Link>
          </div>

          <div className="h-72 my-4">
            {departments.length === 0 ? (
              <div className="h-full flex items-center justify-center text-xs text-neutral-400 font-medium">
                No departmental data available.
              </div>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={departments} margin={{ top: 10, right: 10, left: -20, bottom: 20 }}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#F3F4F6" />
                  <XAxis
                    dataKey="department_name"
                    tick={{ fill: '#6B7280', fontSize: 11, fontWeight: 500 }}
                    axisLine={{ stroke: '#E5E7EB' }}
                    tickLine={false}
                  />
                  <YAxis
                    domain={[0, 100]}
                    tick={{ fill: '#6B7280', fontSize: 11 }}
                    axisLine={false}
                    tickLine={false}
                    unit="%"
                  />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#FFFFFF',
                      borderRadius: '1rem',
                      border: '1px solid #E5E7EB',
                      boxShadow: '0 8px 24px -4px rgba(0, 0, 0, 0.08)',
                      fontSize: '12px',
                    }}
                    formatter={(val: any) => [`${val}%`, 'Avg Score']}
                  />
                  <Bar
                    dataKey="average_compliance_score"
                    name="Avg Score"
                    fill="#000000"
                    radius={[12, 12, 0, 0]}
                    maxBarSize={45}
                  />
                </BarChart>
              </ResponsiveContainer>
            )}
          </div>

          <div className="flex items-center justify-between text-xs text-neutral-500 pt-2 border-t border-neutral-100 font-medium">
            <span>Aggregated across {departments.length} corporate divisions</span>
            <span>Target threshold: 90%+</span>
          </div>
        </Card>
      </div>

      {/* Actionable Bottom Banners */}
      <div className="samsung-card p-6 bg-gradient-to-r from-neutral-900 to-black text-white flex flex-col sm:flex-row items-center justify-between gap-5">
        <div className="space-y-1 text-center sm:text-left">
          <h4 className="text-base font-extrabold tracking-tight">
            Automated Compliance & Verification Center
          </h4>
          <p className="text-xs text-neutral-400 max-w-xl leading-relaxed">
            All statistics reflect live database records. Documents pending review or missing mandatory items automatically trigger notifications for responsible officers.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <Link to="/verification">
            <Button variant="blue" size="sm" icon={<FileCheck2 className="w-4 h-4" />}>
              Review Submissions
            </Button>
          </Link>
        </div>
      </div>

      {/* Author Credit Watermark */}
      <div className="pt-2 flex justify-end">
        <AuthorWatermark />
      </div>
    </div>
  );
};
