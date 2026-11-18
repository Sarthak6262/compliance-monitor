import React, { useState, useEffect } from 'react';
import {
  ShieldAlert,
  ShieldCheck,
  RotateCw,
  Search,
  Clock,
  ArrowUpRight,
  FileX,
  FileWarning
} from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { complianceService } from '../../services/compliance.service';
import {
  ComplianceSummary,
  ExpiredEmployeeItem,
  ExpiringEmployeeItem,
  MissingEmployeeItem
} from '../../types/compliance.types';
import { Button } from '../../components/common/Button';
import { DataTable, Column } from '../../components/common/DataTable';
import { formatDate, getComplianceScoreBadge } from '../../utils/formatters';
import { toast } from 'sonner';

export const ComplianceMonitoringPage: React.FC = () => {
  const navigate = useNavigate();

  const [summary, setSummary] = useState<ComplianceSummary | null>(null);
  const [missingEmployees, setMissingEmployees] = useState<MissingEmployeeItem[]>([]);
  const [expiredEmployees, setExpiredEmployees] = useState<ExpiredEmployeeItem[]>([]);
  const [expiringEmployees, setExpiringEmployees] = useState<ExpiringEmployeeItem[]>([]);

  const [activeTab, setActiveTab] = useState<'MISSING' | 'EXPIRED' | 'EXPIRING'>('MISSING');
  const [loading, setLoading] = useState(true);
  const [recalculating, setRecalculating] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');

  const loadComplianceData = async () => {
    try {
      setLoading(true);
      const [sumData, missData, expData, expiringData] = await Promise.all([
        complianceService.getSummary(),
        complianceService.getMissingDocuments(),
        complianceService.getExpiredDocuments(),
        complianceService.getExpiringDocuments(30)
      ]);
      setSummary(sumData);
      setMissingEmployees(missData);
      setExpiredEmployees(expData);
      setExpiringEmployees(expiringData);
    } catch (err: any) {
      toast.error(err.message || 'Failed to load compliance data.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadComplianceData();
  }, []);

  const handleRecalculateAll = async () => {
    try {
      setRecalculating(true);
      const result = await complianceService.recalculateAll();
      toast.success(
        `Compliance audit completed! Evaluated ${result.evaluated_employees} active employees.`
      );
      await loadComplianceData();
    } catch (err: any) {
      toast.error(err.message || 'Failed to recalculate compliance.');
    } finally {
      setRecalculating(false);
    }
  };

  // Filter missing
  const filteredMissing = missingEmployees.filter((item) => {
    const q = searchQuery.toLowerCase();
    const name = item.employee?.employee_name || '';
    const dept = item.employee?.department || '';
    return (
      name.toLowerCase().includes(q) ||
      item.employee.employee_id.toLowerCase().includes(q) ||
      dept.toLowerCase().includes(q)
    );
  });

  // Filter expired
  const filteredExpired = expiredEmployees.filter((item) => {
    const q = searchQuery.toLowerCase();
    const name = item.employee?.employee_name || '';
    const dept = item.employee?.department || '';
    return (
      name.toLowerCase().includes(q) ||
      item.employee.employee_id.toLowerCase().includes(q) ||
      dept.toLowerCase().includes(q)
    );
  });

  // Filter expiring
  const filteredExpiring = expiringEmployees.filter((item) => {
    const q = searchQuery.toLowerCase();
    const name = item.employee?.employee_name || '';
    const dept = item.employee?.department || '';
    return (
      name.toLowerCase().includes(q) ||
      item.employee.employee_id.toLowerCase().includes(q) ||
      dept.toLowerCase().includes(q)
    );
  });

  // Table Columns for Missing Documents
  const missingColumns: Column<MissingEmployeeItem>[] = [
    {
      header: 'Employee',
      cell: (item) => (
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-full bg-samsung-surface flex items-center justify-center font-bold text-xs text-samsung-black border border-gray-200">
            {item.employee?.employee_name ? item.employee.employee_name.slice(0, 2).toUpperCase() : 'EM'}
          </div>
          <div>
            <p className="font-bold text-sm text-samsung-black">
              {item.employee?.employee_name || item.employee.employee_id}
            </p>
            <div className="flex items-center gap-2 text-xs text-samsung-grey">
              <span className="font-mono">{item.employee.employee_id}</span>
              <span>•</span>
              <span>{item.employee.department}</span>
            </div>
          </div>
        </div>
      )
    },
    {
      header: 'Compliance Score',
      cell: (item) => {
        const badge = getComplianceScoreBadge(item.compliance_score);
        return (
          <span className={`inline-flex px-3 py-1 rounded-full font-bold text-xs ${badge.className}`}>
            {badge.label}
          </span>
        );
      }
    },
    {
      header: 'Missing Count',
      cell: (item) => (
        <span className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-bold bg-red-50 text-red-700 border border-red-200">
          <FileX className="w-3.5 h-3.5 mr-1" />
          {item.missing_documents_count} Missing
        </span>
      )
    },
    {
      header: 'Compliance Reasons',
      cell: (item) => (
        <div className="space-y-1 max-w-sm">
          {item.reasons.map((r, i) => (
            <p key={i} className="text-xs text-samsung-black font-medium leading-tight">
              • {r}
            </p>
          ))}
        </div>
      )
    },
    {
      header: 'Action',
      align: 'right',
      cell: (item) => (
        <Button
          variant="outline"
          size="sm"
          onClick={() => navigate(`/employees/${item.employee.employee_id}`)}
          className="text-xs h-8 px-3 rounded-full"
        >
          View Dossier
          <ArrowUpRight className="w-3.5 h-3.5 ml-1" />
        </Button>
      )
    }
  ];

  // Table Columns for Expired Documents
  const expiredColumns: Column<ExpiredEmployeeItem>[] = [
    {
      header: 'Employee',
      cell: (item) => (
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-full bg-samsung-surface flex items-center justify-center font-bold text-xs text-samsung-black border border-gray-200">
            {item.employee?.employee_name ? item.employee.employee_name.slice(0, 2).toUpperCase() : 'EM'}
          </div>
          <div>
            <p className="font-bold text-sm text-samsung-black">
              {item.employee?.employee_name || item.employee.employee_id}
            </p>
            <div className="flex items-center gap-2 text-xs text-samsung-grey">
              <span className="font-mono">{item.employee.employee_id}</span>
              <span>•</span>
              <span>{item.employee.department}</span>
            </div>
          </div>
        </div>
      )
    },
    {
      header: 'Score',
      cell: (item) => {
        const badge = getComplianceScoreBadge(item.compliance_score);
        return (
          <span className={`inline-flex px-3 py-1 rounded-full font-bold text-xs ${badge.className}`}>
            {badge.label}
          </span>
        );
      }
    },
    {
      header: 'Expired Documents',
      cell: (item) => (
        <div className="space-y-1.5">
          {item.expired_documents.map((doc) => (
            <div key={doc.id} className="flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-red-500" />
              <span className="text-xs font-semibold text-samsung-black">
                {doc.document_type_name || 'Document'}
              </span>
              <span className="text-[11px] text-red-600 font-mono">
                Expired: {formatDate(doc.expiry_date)}
              </span>
            </div>
          ))}
        </div>
      )
    },
    {
      header: 'Action',
      align: 'right',
      cell: (item) => (
        <Button
          variant="outline"
          size="sm"
          onClick={() => navigate(`/employees/${item.employee.employee_id}`)}
          className="text-xs h-8 px-3 rounded-full"
        >
          Resolve Expiry
          <ArrowUpRight className="w-3.5 h-3.5 ml-1" />
        </Button>
      )
    }
  ];

  // Table Columns for Expiring Documents
  const expiringColumns: Column<ExpiringEmployeeItem>[] = [
    {
      header: 'Employee',
      cell: (item) => (
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-full bg-samsung-surface flex items-center justify-center font-bold text-xs text-samsung-black border border-gray-200">
            {item.employee?.employee_name ? item.employee.employee_name.slice(0, 2).toUpperCase() : 'EM'}
          </div>
          <div>
            <p className="font-bold text-sm text-samsung-black">
              {item.employee?.employee_name || item.employee.employee_id}
            </p>
            <div className="flex items-center gap-2 text-xs text-samsung-grey">
              <span className="font-mono">{item.employee.employee_id}</span>
              <span>•</span>
              <span>{item.employee.department}</span>
            </div>
          </div>
        </div>
      )
    },
    {
      header: 'Score',
      cell: (item) => {
        const badge = getComplianceScoreBadge(item.compliance_score);
        return (
          <span className={`inline-flex px-3 py-1 rounded-full font-bold text-xs ${badge.className}`}>
            {badge.label}
          </span>
        );
      }
    },
    {
      header: 'Expiring Soon (<30 Days)',
      cell: (item) => (
        <div className="space-y-1.5">
          {item.expiring_documents.map((doc) => (
            <div key={doc.id} className="flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-amber-500" />
              <span className="text-xs font-semibold text-samsung-black">
                {doc.document_type_name || 'Document'}
              </span>
              <span className="text-[11px] text-amber-700 font-mono">
                Expires on {formatDate(doc.expiry_date)}
              </span>
            </div>
          ))}
        </div>
      )
    },
    {
      header: 'Action',
      align: 'right',
      cell: (item) => (
        <Button
          variant="outline"
          size="sm"
          onClick={() => navigate(`/employees/${item.employee.employee_id}`)}
          className="text-xs h-8 px-3 rounded-full"
        >
          View Dossier
          <ArrowUpRight className="w-3.5 h-3.5 ml-1" />
        </Button>
      )
    }
  ];

  return (
    <div className="space-y-8 max-w-7xl mx-auto">
      {/* Top Banner */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <span className="text-xs font-bold tracking-widest uppercase text-samsung-blue">
            Governance & Auditing
          </span>
          <h1 className="text-3xl font-extrabold text-samsung-black tracking-tight mt-1">
            Compliance Monitoring
          </h1>
          <p className="text-sm text-samsung-grey mt-1">
            Real-time compliance evaluations, missing document audits, and risk indicators.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <Button
            variant="primary"
            onClick={handleRecalculateAll}
            isLoading={recalculating}
            className="rounded-full shadow-md"
          >
            <RotateCw className="w-4 h-4 mr-2" />
            Recalculate All Scores
          </Button>
        </div>
      </div>

      {/* Summary KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <div className="bg-white p-6 rounded-3xl border border-gray-100 shadow-sm">
          <div className="flex items-center justify-between">
            <p className="text-xs font-bold uppercase tracking-wider text-samsung-grey">
              Fully Compliant
            </p>
            <div className="w-8 h-8 rounded-full bg-emerald-50 text-emerald-600 flex items-center justify-center">
              <ShieldCheck className="w-4 h-4" />
            </div>
          </div>
          <p className="text-3xl font-extrabold text-emerald-600 mt-3">
            {summary?.fully_compliant ?? 0}
          </p>
          <p className="text-xs text-samsung-grey mt-1">
            Score ≥ 90% with all mandatory documents
          </p>
        </div>

        <div className="bg-white p-6 rounded-3xl border border-gray-100 shadow-sm">
          <div className="flex items-center justify-between">
            <p className="text-xs font-bold uppercase tracking-wider text-samsung-grey">
              Partially Compliant
            </p>
            <div className="w-8 h-8 rounded-full bg-amber-50 text-amber-600 flex items-center justify-center">
              <Clock className="w-4 h-4" />
            </div>
          </div>
          <p className="text-3xl font-extrabold text-amber-600 mt-3">
            {summary?.partially_compliant ?? 0}
          </p>
          <p className="text-xs text-samsung-grey mt-1">
            Score 70% – 89% with pending renewals
          </p>
        </div>

        <div className="bg-white p-6 rounded-3xl border border-gray-100 shadow-sm">
          <div className="flex items-center justify-between">
            <p className="text-xs font-bold uppercase tracking-wider text-samsung-grey">
              High Risk Workforce
            </p>
            <div className="w-8 h-8 rounded-full bg-red-50 text-red-600 flex items-center justify-center">
              <ShieldAlert className="w-4 h-4" />
            </div>
          </div>
          <p className="text-3xl font-extrabold text-red-600 mt-3">
            {summary?.high_risk ?? 0}
          </p>
          <p className="text-xs text-samsung-grey mt-1">
            Score &lt; 70% or expired mandatory files
          </p>
        </div>

        <div className="bg-white p-6 rounded-3xl border border-gray-100 shadow-sm">
          <div className="flex items-center justify-between">
            <p className="text-xs font-bold uppercase tracking-wider text-samsung-grey">
              Total Deficiencies
            </p>
            <div className="w-8 h-8 rounded-full bg-blue-50 text-samsung-blue flex items-center justify-center">
              <FileWarning className="w-4 h-4" />
            </div>
          </div>
          <p className="text-3xl font-extrabold text-samsung-black mt-3">
            {(summary?.missing_documents ?? 0) + (summary?.expired_documents ?? 0)}
          </p>
          <p className="text-xs text-samsung-grey mt-1">
            {summary?.missing_documents ?? 0} missing • {summary?.expired_documents ?? 0} expired
          </p>
        </div>
      </div>

      {/* Tabs and Filters */}
      <div className="bg-white p-4 rounded-3xl border border-gray-100 shadow-sm flex flex-col md:flex-row items-center justify-between gap-4">
        {/* Navigation Tabs */}
        <div className="flex bg-samsung-surface p-1 rounded-full border border-gray-200">
          <button
            onClick={() => setActiveTab('MISSING')}
            className={`px-4 py-2 text-xs font-bold rounded-full transition-all flex items-center gap-2 ${
              activeTab === 'MISSING'
                ? 'bg-samsung-black text-white shadow-sm'
                : 'text-samsung-grey hover:text-samsung-black'
            }`}
          >
            Missing Mandatory
            <span
              className={`px-2 py-0.5 rounded-full text-[10px] ${
                activeTab === 'MISSING' ? 'bg-red-500 text-white' : 'bg-red-100 text-red-700'
              }`}
            >
              {missingEmployees.length}
            </span>
          </button>

          <button
            onClick={() => setActiveTab('EXPIRED')}
            className={`px-4 py-2 text-xs font-bold rounded-full transition-all flex items-center gap-2 ${
              activeTab === 'EXPIRED'
                ? 'bg-samsung-black text-white shadow-sm'
                : 'text-samsung-grey hover:text-samsung-black'
            }`}
          >
            Expired Files
            <span
              className={`px-2 py-0.5 rounded-full text-[10px] ${
                activeTab === 'EXPIRED' ? 'bg-red-500 text-white' : 'bg-red-100 text-red-700'
              }`}
            >
              {expiredEmployees.length}
            </span>
          </button>

          <button
            onClick={() => setActiveTab('EXPIRING')}
            className={`px-4 py-2 text-xs font-bold rounded-full transition-all flex items-center gap-2 ${
              activeTab === 'EXPIRING'
                ? 'bg-samsung-black text-white shadow-sm'
                : 'text-samsung-grey hover:text-samsung-black'
            }`}
          >
            Expiring Soon
            <span
              className={`px-2 py-0.5 rounded-full text-[10px] ${
                activeTab === 'EXPIRING' ? 'bg-amber-500 text-white' : 'bg-amber-100 text-amber-700'
              }`}
            >
              {expiringEmployees.length}
            </span>
          </button>
        </div>

        {/* Search */}
        <div className="relative w-full md:w-80">
          <Search className="w-4 h-4 absolute left-3.5 top-1/2 -translate-y-1/2 text-samsung-grey" />
          <input
            type="text"
            placeholder="Search by employee or dept..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-10 pr-4 py-2 text-sm bg-samsung-surface rounded-full border border-transparent focus:border-samsung-blue focus:outline-none transition-all"
          />
        </div>
      </div>

      {/* Tables based on Active Tab */}
      {activeTab === 'MISSING' && (
        <DataTable
          columns={missingColumns}
          data={filteredMissing}
          isLoading={loading}
          emptyTitle="Zero Missing Mandatory Documents"
          emptyDescription="Every active employee in the organization has submitted all required baseline documents."
        />
      )}

      {activeTab === 'EXPIRED' && (
        <DataTable
          columns={expiredColumns}
          data={filteredExpired}
          isLoading={loading}
          emptyTitle="No Expired Documents"
          emptyDescription="All uploaded employee credentials and documents are currently within valid date ranges."
        />
      )}

      {activeTab === 'EXPIRING' && (
        <DataTable
          columns={expiringColumns}
          data={filteredExpiring}
          isLoading={loading}
          emptyTitle="No Documents Expiring Soon"
          emptyDescription="No verified employee documents are expiring within the next 30 days."
        />
      )}
    </div>
  );
};
