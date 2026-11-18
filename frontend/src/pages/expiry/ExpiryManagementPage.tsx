import React, { useState, useEffect } from 'react';
import {
  Calendar,
  Clock,
  BellRing,
  Download,
  ArrowUpRight,
  ShieldAlert,
  Search
} from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { complianceService } from '../../services/compliance.service';
import { notificationService } from '../../services/notification.service';
import { documentService } from '../../services/document.service';
import { ExpiredEmployeeItem, ExpiringEmployeeItem } from '../../types/compliance.types';
import { Button } from '../../components/common/Button';
import { DataTable, Column } from '../../components/common/DataTable';
import { formatDate, formatFileSize } from '../../utils/formatters';
import { toast } from 'sonner';

export const ExpiryManagementPage: React.FC = () => {
  const navigate = useNavigate();

  const [expiredList, setExpiredList] = useState<ExpiredEmployeeItem[]>([]);
  const [expiringList, setExpiringList] = useState<ExpiringEmployeeItem[]>([]);
  const [windowDays, setWindowDays] = useState<number>(30);

  const [activeTab, setActiveTab] = useState<'EXPIRED' | 'EXPIRING'>('EXPIRED');
  const [loading, setLoading] = useState(true);
  const [triggeringSweep, setTriggeringSweep] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');

  const loadExpiryData = async () => {
    try {
      setLoading(true);
      const [expired, expiring] = await Promise.all([
        complianceService.getExpiredDocuments(),
        complianceService.getExpiringDocuments(windowDays)
      ]);
      setExpiredList(expired);
      setExpiringList(expiring);
    } catch (err: any) {
      toast.error(err.message || 'Failed to load expiry data.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadExpiryData();
  }, [windowDays]);

  const handleTriggerSweep = async () => {
    try {
      setTriggeringSweep(true);
      const res = await notificationService.triggerReminderSweep();
      toast.success(
        `Automated sweep completed: ${res.total_generated} alerts dispatched (${res.expired_reminders} expired, ${res.expiring_reminders} expiring soon).`
      );
      loadExpiryData();
    } catch (err: any) {
      toast.error(err.message || 'Failed to dispatch reminders.');
    } finally {
      setTriggeringSweep(false);
    }
  };

  const handleDownload = async (docId: number, filename: string) => {
    try {
      toast.info('Downloading file...');
      await documentService.downloadDocument(docId, filename);
    } catch (err: any) {
      toast.error(err.message || 'Download failed.');
    }
  };

  // Flatten expired items for granular table
  const flattenedExpired = expiredList.flatMap((item) =>
    item.expired_documents.map((doc) => ({
      ...doc,
      employee: item.employee,
      compliance_score: item.compliance_score
    }))
  );

  // Flatten expiring items
  const flattenedExpiring = expiringList.flatMap((item) =>
    item.expiring_documents.map((doc) => ({
      ...doc,
      employee: item.employee,
      compliance_score: item.compliance_score
    }))
  );

  const filterList = (items: typeof flattenedExpired) =>
    items.filter((item) => {
      const q = searchQuery.toLowerCase();
      const empName = item.employee?.employee_name || '';
      return (
        empName.toLowerCase().includes(q) ||
        item.employee_id.toLowerCase().includes(q) ||
        (item.document_type_name && item.document_type_name.toLowerCase().includes(q)) ||
        item.file_name.toLowerCase().includes(q)
      );
    });

  const filteredExpiredDocs = filterList(flattenedExpired);
  const filteredExpiringDocs = filterList(flattenedExpiring);

  const columns: Column<any>[] = [
    {
      header: 'Employee',
      cell: (item) => (
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-full bg-samsung-surface flex items-center justify-center font-bold text-xs text-samsung-black border border-gray-200">
            {item.employee?.employee_name ? item.employee.employee_name.slice(0, 2).toUpperCase() : 'EM'}
          </div>
          <div>
            <p className="font-bold text-sm text-samsung-black">
              {item.employee?.employee_name || item.employee_id}
            </p>
            <div className="flex items-center gap-2 text-xs text-samsung-grey">
              <span className="font-mono">{item.employee_id}</span>
              <span>•</span>
              <span>{item.employee?.department || 'Department'}</span>
            </div>
          </div>
        </div>
      )
    },
    {
      header: 'Document Name',
      cell: (item) => (
        <div>
          <p className="font-semibold text-sm text-samsung-black">
            {item.document_type_name || `Doc #${item.document_type_id}`}
          </p>
          <p className="text-xs text-samsung-grey font-mono truncate max-w-xs mt-0.5">
            {item.file_name} ({formatFileSize(item.file_size)})
          </p>
        </div>
      )
    },
    {
      header: 'Expiry Date',
      cell: (item) => (
        <div>
          <span
            className={`font-semibold text-xs px-2.5 py-1 rounded-full ${
              activeTab === 'EXPIRED'
                ? 'bg-red-50 text-red-700 border border-red-200'
                : 'bg-amber-50 text-amber-700 border border-amber-200'
            }`}
          >
            {formatDate(item.expiry_date)}
          </span>
        </div>
      )
    },
    {
      header: 'Actions',
      align: 'right',
      cell: (item) => (
        <div className="flex items-center justify-end gap-2">
          <button
            onClick={() => handleDownload(item.id, item.file_name)}
            title="Download Document"
            className="p-2 text-samsung-grey hover:text-samsung-blue hover:bg-samsung-surface rounded-full transition-colors"
          >
            <Download className="w-4 h-4" />
          </button>
          <Button
            variant="outline"
            size="sm"
            onClick={() => navigate(`/employees/${item.employee_id}`)}
            className="text-xs h-8 px-3 rounded-full"
          >
            View Dossier
            <ArrowUpRight className="w-3.5 h-3.5 ml-1" />
          </Button>
        </div>
      )
    }
  ];

  return (
    <div className="space-y-8 max-w-7xl mx-auto">
      {/* Top Banner */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <span className="text-xs font-bold tracking-widest uppercase text-samsung-blue">
            Validity Lifecycle
          </span>
          <h1 className="text-3xl font-extrabold text-samsung-black tracking-tight mt-1">
            Expiry Monitoring
          </h1>
          <p className="text-sm text-samsung-grey mt-1">
            Track certificate, visa, passport and contract validity timelines before compliance lapses occur.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <Button
            variant="primary"
            onClick={handleTriggerSweep}
            isLoading={triggeringSweep}
            className="rounded-full shadow-md"
          >
            <BellRing className="w-4 h-4 mr-2" />
            Dispatch Expiry Reminders
          </Button>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-5">
        <div className="bg-white p-6 rounded-3xl border border-gray-100 shadow-sm flex items-center justify-between">
          <div>
            <p className="text-xs font-bold uppercase tracking-wider text-red-600">
              Already Expired
            </p>
            <p className="text-3xl font-extrabold text-samsung-black mt-2">
              {flattenedExpired.length}
            </p>
            <p className="text-xs text-samsung-grey mt-1">
              Affecting {expiredList.length} unique employees
            </p>
          </div>
          <div className="w-12 h-12 rounded-2xl bg-red-50 text-red-600 flex items-center justify-center">
            <ShieldAlert className="w-6 h-6" />
          </div>
        </div>

        <div className="bg-white p-6 rounded-3xl border border-gray-100 shadow-sm flex items-center justify-between">
          <div>
            <p className="text-xs font-bold uppercase tracking-wider text-amber-600">
              Expiring in {windowDays} Days
            </p>
            <p className="text-3xl font-extrabold text-samsung-black mt-2">
              {flattenedExpiring.length}
            </p>
            <p className="text-xs text-samsung-grey mt-1">
              Affecting {expiringList.length} employees
            </p>
          </div>
          <div className="w-12 h-12 rounded-2xl bg-amber-50 text-amber-600 flex items-center justify-center">
            <Clock className="w-6 h-6" />
          </div>
        </div>

        <div className="bg-white p-6 rounded-3xl border border-gray-100 shadow-sm flex items-center justify-between">
          <div>
            <p className="text-xs font-bold uppercase tracking-wider text-samsung-blue">
              Total Monitored
            </p>
            <p className="text-3xl font-extrabold text-samsung-black mt-2">
              {flattenedExpired.length + flattenedExpiring.length}
            </p>
            <p className="text-xs text-samsung-grey mt-1">
              Active documents requiring HR action
            </p>
          </div>
          <div className="w-12 h-12 rounded-2xl bg-blue-50 text-samsung-blue flex items-center justify-center">
            <Calendar className="w-6 h-6" />
          </div>
        </div>
      </div>

      {/* Filter and Tab Bar */}
      <div className="bg-white p-4 rounded-3xl border border-gray-100 shadow-sm flex flex-col md:flex-row items-center justify-between gap-4">
        <div className="flex bg-samsung-surface p-1 rounded-full border border-gray-200">
          <button
            onClick={() => setActiveTab('EXPIRED')}
            className={`px-4 py-2 text-xs font-bold rounded-full transition-all flex items-center gap-2 ${
              activeTab === 'EXPIRED'
                ? 'bg-samsung-black text-white shadow-sm'
                : 'text-samsung-grey hover:text-samsung-black'
            }`}
          >
            Expired Documents
            <span
              className={`px-2 py-0.5 rounded-full text-[10px] ${
                activeTab === 'EXPIRED' ? 'bg-red-500 text-white' : 'bg-red-100 text-red-700'
              }`}
            >
              {flattenedExpired.length}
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
              {flattenedExpiring.length}
            </span>
          </button>
        </div>

        <div className="flex items-center gap-3 w-full md:w-auto">
          {/* Expiry Window selector */}
          {activeTab === 'EXPIRING' && (
            <select
              value={windowDays}
              onChange={(e) => setWindowDays(Number(e.target.value))}
              className="text-xs font-semibold px-3 py-2 bg-samsung-surface rounded-full border border-gray-200 text-samsung-black focus:outline-none"
            >
              <option value="15">Within 15 Days</option>
              <option value="30">Within 30 Days</option>
              <option value="60">Within 60 Days</option>
              <option value="90">Within 90 Days</option>
            </select>
          )}

          {/* Search Bar */}
          <div className="relative w-full md:w-72">
            <Search className="w-4 h-4 absolute left-3.5 top-1/2 -translate-y-1/2 text-samsung-grey" />
            <input
              type="text"
              placeholder="Search documents or employees..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-10 pr-4 py-2 text-sm bg-samsung-surface rounded-full border border-transparent focus:border-samsung-blue focus:outline-none transition-all"
            />
          </div>
        </div>
      </div>

      {/* Table */}
      {activeTab === 'EXPIRED' ? (
        <DataTable
          columns={columns}
          data={filteredExpiredDocs}
          isLoading={loading}
          emptyTitle="No Expired Documents"
          emptyDescription="All submitted employee records are currently valid and active."
        />
      ) : (
        <DataTable
          columns={columns}
          data={filteredExpiringDocs}
          isLoading={loading}
          emptyTitle={`No Documents Expiring in ${windowDays} Days`}
          emptyDescription="No document expirations require attention within this timeframe."
        />
      )}
    </div>
  );
};
