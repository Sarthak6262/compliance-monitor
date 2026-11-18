import React, { useState, useEffect } from 'react';
import {
  FileBarChart,
  Printer,
  Building,
  FileSpreadsheet
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell
} from 'recharts';
import { dashboardService } from '../../services/dashboard.service';
import { ComplianceReportData, DepartmentMetric } from '../../types/dashboard.types';
import { Button } from '../../components/common/Button';
import { DataTable, Column } from '../../components/common/DataTable';
import { getComplianceScoreBadge } from '../../utils/formatters';
import { toast } from 'sonner';

export const ReportsPage: React.FC = () => {
  const [reportData, setReportData] = useState<ComplianceReportData | null>(null);
  const [loading, setLoading] = useState(true);
  const [exporting, setExporting] = useState(false);

  const fetchReport = async () => {
    try {
      setLoading(true);
      const data = await dashboardService.getReport();
      setReportData(data);
    } catch (err: any) {
      toast.error(err.message || 'Failed to load report data.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchReport();
  }, []);

  const handleExportCsv = async () => {
    try {
      setExporting(true);
      toast.info('Generating compliance dataset CSV...');
      await dashboardService.exportCsv();
      toast.success('Compliance CSV exported successfully!');
    } catch (err: any) {
      toast.error(err.message || 'Failed to export CSV.');
    } finally {
      setExporting(false);
    }
  };

  const handlePrint = () => {
    window.print();
  };

  const columns: Column<DepartmentMetric>[] = [
    {
      header: 'Department',
      cell: (dept) => (
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-full bg-samsung-surface flex items-center justify-center font-bold text-xs text-samsung-black border border-gray-200">
            <Building className="w-4 h-4 text-samsung-blue" />
          </div>
          <div>
            <p className="font-bold text-sm text-samsung-black">{dept.department_name}</p>
            <p className="text-xs text-samsung-grey">{dept.total_employees} Employees</p>
          </div>
        </div>
      )
    },
    {
      header: 'Headcount',
      cell: (dept) => (
        <span className="font-semibold text-xs text-samsung-black">
          {dept.total_employees} members
        </span>
      )
    },
    {
      header: 'Compliant vs Non-Compliant',
      cell: (dept) => (
        <div className="flex items-center gap-2 text-xs">
          <span className="font-bold text-emerald-600">{dept.compliant_employees} compliant</span>
          <span className="text-samsung-grey">/</span>
          <span className="font-bold text-red-600">{dept.non_compliant_employees} non-compliant</span>
        </div>
      )
    },
    {
      header: 'Missing Documents',
      cell: (dept) => (
        <span
          className={`text-xs font-bold px-2.5 py-1 rounded-full ${
            dept.total_missing_documents > 0
              ? 'bg-red-50 text-red-700 border border-red-200'
              : 'bg-emerald-50 text-emerald-700 border border-emerald-200'
          }`}
        >
          {dept.total_missing_documents} missing
        </span>
      )
    },
    {
      header: 'Compliance Score',
      align: 'right',
      cell: (dept) => {
        const badge = getComplianceScoreBadge(dept.average_compliance_score);
        return (
          <div className="flex justify-end">
            <span className={`inline-flex px-3 py-1 rounded-full font-bold text-xs ${badge.className}`}>
              {badge.label}
            </span>
          </div>
        );
      }
    }
  ];

  if (loading) {
    return (
      <div className="space-y-6 max-w-7xl mx-auto animate-pulse">
        <div className="h-20 bg-gray-200 rounded-3xl" />
        <div className="grid grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-28 bg-gray-200 rounded-3xl" />
          ))}
        </div>
        <div className="h-80 bg-gray-200 rounded-3xl" />
      </div>
    );
  }

  const overview = reportData?.overview;
  const deptList = reportData?.department_breakdown || [];

  return (
    <div className="space-y-8 max-w-7xl mx-auto print:p-0">
      {/* Top Banner */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <span className="text-xs font-bold tracking-widest uppercase text-samsung-blue">
            Auditing & Insights
          </span>
          <h1 className="text-3xl font-extrabold text-samsung-black tracking-tight mt-1">
            Executive Compliance Report
          </h1>
          <p className="text-sm text-samsung-grey mt-1">
            Comprehensive compliance breakdown, department analytics, and exportable audit records.
          </p>
        </div>

        <div className="flex items-center gap-3 print:hidden">
          <Button
            variant="outline"
            onClick={handlePrint}
            className="rounded-full"
          >
            <Printer className="w-4 h-4 mr-2" />
            Print Report
          </Button>

          <Button
            variant="primary"
            onClick={handleExportCsv}
            isLoading={exporting}
            className="rounded-full shadow-md"
          >
            <FileSpreadsheet className="w-4 h-4 mr-2" />
            Export CSV Dataset
          </Button>
        </div>
      </div>

      {/* Executive Narrative Callout */}
      {reportData?.summary_text && (
        <div className="bg-samsung-black text-white p-8 rounded-3xl shadow-lg relative overflow-hidden">
          <div className="relative z-10">
            <span className="text-xs font-bold tracking-widest uppercase text-samsung-blue">
              Executive Audit Summary
            </span>
            <p className="text-base sm:text-lg font-medium leading-relaxed mt-2 max-w-4xl text-gray-200">
              {reportData.summary_text}
            </p>
          </div>
          <div className="absolute right-0 bottom-0 translate-x-8 translate-y-8 opacity-10 pointer-events-none">
            <FileBarChart className="w-64 h-64 text-white" />
          </div>
        </div>
      )}

      {/* Key Numbers Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <div className="bg-white p-6 rounded-3xl border border-gray-100 shadow-sm">
          <p className="text-xs font-bold uppercase tracking-wider text-samsung-grey">
            Total Workforce
          </p>
          <p className="text-3xl font-extrabold text-samsung-black mt-2">
            {overview?.total_employees ?? 0}
          </p>
          <p className="text-xs text-samsung-grey mt-1">Monitored employees</p>
        </div>

        <div className="bg-white p-6 rounded-3xl border border-gray-100 shadow-sm">
          <p className="text-xs font-bold uppercase tracking-wider text-samsung-grey">
            Average Score
          </p>
          <p className="text-3xl font-extrabold text-samsung-blue mt-2">
            {overview?.average_compliance_score ?? 0}%
          </p>
          <p className="text-xs text-samsung-grey mt-1">Organization-wide index</p>
        </div>

        <div className="bg-white p-6 rounded-3xl border border-gray-100 shadow-sm">
          <p className="text-xs font-bold uppercase tracking-wider text-emerald-600">
            Fully Compliant
          </p>
          <p className="text-3xl font-extrabold text-emerald-600 mt-2">
            {overview?.fully_compliant_employees ?? 0}
          </p>
          <p className="text-xs text-samsung-grey mt-1">Zero deficiencies</p>
        </div>

        <div className="bg-white p-6 rounded-3xl border border-gray-100 shadow-sm">
          <p className="text-xs font-bold uppercase tracking-wider text-red-600">
            High Risk Employees
          </p>
          <p className="text-3xl font-extrabold text-red-600 mt-2">
            {overview?.high_risk_employees ?? 0}
          </p>
          <p className="text-xs text-samsung-grey mt-1">Requires immediate escalation</p>
        </div>
      </div>

      {/* Department Chart */}
      {deptList.length > 0 && (
        <div className="bg-white p-8 rounded-3xl border border-gray-100 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-extrabold text-lg text-samsung-black">
                Department Compliance Comparison
              </h3>
              <p className="text-xs text-samsung-grey">
                Average compliance rating (%) across all functional units
              </p>
            </div>
          </div>

          <div className="h-72 w-full pt-4">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={deptList}
                margin={{ top: 10, right: 10, left: -20, bottom: 20 }}
              >
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E5E7EB" />
                <XAxis
                  dataKey="department_name"
                  tickLine={false}
                  axisLine={false}
                  tick={{ fontSize: 12, fill: '#6B7280' }}
                />
                <YAxis
                  domain={[0, 100]}
                  tickLine={false}
                  axisLine={false}
                  tick={{ fontSize: 12, fill: '#6B7280' }}
                />
                <Tooltip
                  cursor={{ fill: '#F4F5F7' }}
                  contentStyle={{
                    borderRadius: '16px',
                    border: '1px solid #E5E7EB',
                    boxShadow: '0 4px 12px rgba(0,0,0,0.05)'
                  }}
                  formatter={(val: any) => [`${val}%`, 'Average Score']}
                />
                <Bar
                  dataKey="average_compliance_score"
                  radius={[8, 8, 0, 0]}
                  maxBarSize={48}
                >
                  {deptList.map((entry, index) => {
                    const score = entry.average_compliance_score;
                    const fill =
                      score >= 90 ? '#10B981' : score >= 70 ? '#F59E0B' : '#EF4444';
                    return <Cell key={`cell-${index}`} fill={fill} />;
                  })}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* Detailed Department Table */}
      <div className="space-y-4">
        <h3 className="font-extrabold text-lg text-samsung-black">
          Departmental Compliance Register
        </h3>
        <DataTable
          columns={columns}
          data={deptList}
          isLoading={false}
          emptyTitle="No departments found"
          emptyDescription="No department data is currently registered in the database."
        />
      </div>
    </div>
  );
};
