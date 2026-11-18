import React, { useState, useEffect } from 'react';
import {
  Clock,
  FileCheck,
  Search,
  Download,
  FileText,
  RotateCw,
  Check,
  X
} from 'lucide-react';
import { verificationService } from '../../services/verification.service';
import { documentService } from '../../services/document.service';
import { EmployeeDocument } from '../../types/document.types';
import { Button } from '../../components/common/Button';
import { DataTable, Column } from '../../components/common/DataTable';
import { formatDate, formatFileSize, getVerificationStatusBadge } from '../../utils/formatters';
import { Modal } from '../../components/common/Modal';
import { toast } from 'sonner';

export const VerificationQueuePage: React.FC = () => {
  const [documents, setDocuments] = useState<EmployeeDocument[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<'ALL' | 'SUBMITTED' | 'UNDER_REVIEW'>('ALL');
  const [overdueThreshold, setOverdueThreshold] = useState<number | undefined>(undefined);

  // Modals state
  const [verifyTarget, setVerifyTarget] = useState<EmployeeDocument | null>(null);
  const [verifyComments, setVerifyComments] = useState('');
  const [isVerifying, setIsVerifying] = useState(false);

  const [rejectTarget, setRejectTarget] = useState<EmployeeDocument | null>(null);
  const [rejectionReason, setRejectionReason] = useState('Illegible or blurry document');
  const [rejectionComments, setRejectionComments] = useState('');
  const [isRejecting, setIsRejecting] = useState(false);

  const fetchQueue = async () => {
    try {
      setRefreshing(true);
      const data = await verificationService.getPendingDocuments(overdueThreshold);
      setDocuments(data);
    } catch (err: any) {
      toast.error(err.message || 'Failed to fetch verification queue.');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    fetchQueue();
  }, [overdueThreshold]);

  const handleStartReview = async (doc: EmployeeDocument) => {
    try {
      await verificationService.startReview(doc.id);
      toast.success(`Started review for ${doc.document_type_name || 'document'}`);
      fetchQueue();
    } catch (err: any) {
      toast.error(err.message || 'Failed to start review.');
    }
  };

  const handleConfirmVerify = async () => {
    if (!verifyTarget) return;
    try {
      setIsVerifying(true);
      await verificationService.verifyDocument(verifyTarget.id, verifyComments.trim() || undefined);
      toast.success(`Document #${verifyTarget.id} successfully verified!`);
      setVerifyTarget(null);
      setVerifyComments('');
      fetchQueue();
    } catch (err: any) {
      toast.error(err.message || 'Failed to verify document.');
    } finally {
      setIsVerifying(false);
    }
  };

  const handleConfirmReject = async () => {
    if (!rejectTarget) return;
    if (!rejectionReason) {
      toast.error('Rejection reason is mandatory.');
      return;
    }
    try {
      setIsRejecting(true);
      await verificationService.rejectDocument(
        rejectTarget.id,
        rejectionReason,
        rejectionComments.trim() || undefined
      );
      toast.success(`Document #${rejectTarget.id} marked as REJECTED.`);
      setRejectTarget(null);
      setRejectionReason('Illegible or blurry document');
      setRejectionComments('');
      fetchQueue();
    } catch (err: any) {
      toast.error(err.message || 'Failed to reject document.');
    } finally {
      setIsRejecting(false);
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

  const filteredDocs = documents.filter((doc) => {
    const empName = doc.employee_name || '';
    const docName = doc.document_type_name || '';
    const matchesSearch =
      empName.toLowerCase().includes(searchQuery.toLowerCase()) ||
      doc.employee_id.toLowerCase().includes(searchQuery.toLowerCase()) ||
      docName.toLowerCase().includes(searchQuery.toLowerCase()) ||
      doc.file_name.toLowerCase().includes(searchQuery.toLowerCase());

    const matchesStatus =
      statusFilter === 'ALL'
        ? true
        : doc.verification_status === statusFilter;

    return matchesSearch && matchesStatus;
  });

  const submittedCount = documents.filter((d) => d.verification_status === 'SUBMITTED').length;
  const underReviewCount = documents.filter((d) => d.verification_status === 'UNDER_REVIEW').length;

  const columns: Column<EmployeeDocument>[] = [
    {
      header: 'Employee',
      cell: (doc) => (
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-full bg-samsung-surface flex items-center justify-center font-bold text-xs text-samsung-black border border-gray-200">
            {doc.employee_name ? doc.employee_name.slice(0, 2).toUpperCase() : 'EM'}
          </div>
          <div>
            <p className="font-bold text-sm text-samsung-black">
              {doc.employee_name || doc.employee_id}
            </p>
            <div className="flex items-center gap-2 text-xs text-samsung-grey">
              <span className="font-mono">{doc.employee_id}</span>
              {doc.department && (
                <>
                  <span>•</span>
                  <span>{doc.department}</span>
                </>
              )}
            </div>
          </div>
        </div>
      )
    },
    {
      header: 'Document Type',
      cell: (doc) => (
        <div>
          <div className="flex items-center gap-2">
            <p className="font-semibold text-sm text-samsung-black">
              {doc.document_type_name || `Doc #${doc.document_type_id}`}
            </p>
            {doc.is_mandatory && (
              <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded-full bg-red-50 text-red-600 border border-red-200">
                Mandatory
              </span>
            )}
          </div>
          <p className="text-xs text-samsung-grey mt-0.5 font-mono truncate max-w-xs">
            {doc.file_name} ({formatFileSize(doc.file_size)})
          </p>
        </div>
      )
    },
    {
      header: 'Submitted On',
      cell: (doc) => (
        <div className="text-xs text-samsung-black font-medium">
          {formatDate(doc.submission_date)}
          {doc.expiry_date && (
            <div className="text-[11px] text-samsung-grey mt-0.5">
              Expires: {formatDate(doc.expiry_date)}
            </div>
          )}
        </div>
      )
    },
    {
      header: 'Queue Status',
      cell: (doc) => {
        const badge = getVerificationStatusBadge(doc.verification_status);
        return (
          <span className={`inline-flex px-3 py-1 rounded-full font-bold text-[11px] ${badge.className}`}>
            {badge.label}
          </span>
        );
      }
    },
    {
      header: 'Actions',
      align: 'right',
      cell: (doc) => (
        <div className="flex items-center justify-end gap-2">
          <button
            onClick={() => handleDownload(doc.id, doc.file_name)}
            title="Download & View"
            className="p-2 text-samsung-grey hover:text-samsung-blue hover:bg-samsung-surface rounded-full transition-colors"
          >
            <Download className="w-4 h-4" />
          </button>

          {doc.verification_status === 'SUBMITTED' && (
            <Button
              variant="outline"
              size="sm"
              onClick={() => handleStartReview(doc)}
              className="text-xs h-8 px-3"
            >
              Start Review
            </Button>
          )}

          <Button
            variant="primary"
            size="sm"
            onClick={() => {
              setVerifyTarget(doc);
              setVerifyComments('');
            }}
            className="text-xs h-8 px-3 bg-emerald-600 hover:bg-emerald-700 text-white"
          >
            <Check className="w-3.5 h-3.5 mr-1" />
            Verify
          </Button>

          <Button
            variant="danger"
            size="sm"
            onClick={() => {
              setRejectTarget(doc);
              setRejectionReason('Illegible or blurry document');
              setRejectionComments('');
            }}
            className="text-xs h-8 px-3"
          >
            <X className="w-3.5 h-3.5 mr-1" />
            Reject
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
            Compliance Operations
          </span>
          <h1 className="text-3xl font-extrabold text-samsung-black tracking-tight mt-1">
            Verification Queue
          </h1>
          <p className="text-sm text-samsung-grey mt-1">
            Review and adjudicate pending employee document submissions with complete audit logs.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <Button
            variant="outline"
            onClick={fetchQueue}
            isLoading={refreshing}
            className="rounded-full"
          >
            <RotateCw className="w-4 h-4 mr-2" />
            Refresh Queue
          </Button>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-5">
        <div className="bg-white p-6 rounded-3xl border border-gray-100 shadow-sm flex items-center justify-between">
          <div>
            <p className="text-xs font-bold uppercase tracking-wider text-samsung-grey">
              Total In Queue
            </p>
            <p className="text-3xl font-extrabold text-samsung-black mt-2">
              {documents.length}
            </p>
          </div>
          <div className="w-12 h-12 rounded-2xl bg-amber-50 text-amber-600 flex items-center justify-center">
            <Clock className="w-6 h-6" />
          </div>
        </div>

        <div className="bg-white p-6 rounded-3xl border border-gray-100 shadow-sm flex items-center justify-between">
          <div>
            <p className="text-xs font-bold uppercase tracking-wider text-samsung-grey">
              Awaiting Review
            </p>
            <p className="text-3xl font-extrabold text-samsung-black mt-2">
              {submittedCount}
            </p>
          </div>
          <div className="w-12 h-12 rounded-2xl bg-blue-50 text-samsung-blue flex items-center justify-center">
            <FileText className="w-6 h-6" />
          </div>
        </div>

        <div className="bg-white p-6 rounded-3xl border border-gray-100 shadow-sm flex items-center justify-between">
          <div>
            <p className="text-xs font-bold uppercase tracking-wider text-samsung-grey">
              Under Review
            </p>
            <p className="text-3xl font-extrabold text-samsung-black mt-2">
              {underReviewCount}
            </p>
          </div>
          <div className="w-12 h-12 rounded-2xl bg-purple-50 text-purple-600 flex items-center justify-center">
            <FileCheck className="w-6 h-6" />
          </div>
        </div>
      </div>

      {/* Filter and Search Bar */}
      <div className="bg-white p-4 rounded-3xl border border-gray-100 shadow-sm flex flex-col md:flex-row items-center justify-between gap-4">
        <div className="relative w-full md:w-80">
          <Search className="w-4 h-4 absolute left-3.5 top-1/2 -translate-y-1/2 text-samsung-grey" />
          <input
            type="text"
            placeholder="Search queue by employee or doc..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-10 pr-4 py-2 text-sm bg-samsung-surface rounded-full border border-transparent focus:border-samsung-blue focus:outline-none transition-all"
          />
        </div>

        <div className="flex flex-wrap items-center gap-3 w-full md:w-auto">
          {/* Status Segmented Buttons */}
          <div className="flex bg-samsung-surface p-1 rounded-full border border-gray-200">
            {(['ALL', 'SUBMITTED', 'UNDER_REVIEW'] as const).map((tab) => (
              <button
                key={tab}
                onClick={() => setStatusFilter(tab)}
                className={`px-3.5 py-1.5 text-xs font-semibold rounded-full transition-all ${
                  statusFilter === tab
                    ? 'bg-samsung-black text-white shadow-sm'
                    : 'text-samsung-grey hover:text-samsung-black'
                }`}
              >
                {tab === 'ALL' ? 'All Pending' : tab === 'SUBMITTED' ? 'Submitted' : 'Under Review'}
              </button>
            ))}
          </div>

          {/* Age threshold */}
          <select
            value={overdueThreshold ?? ''}
            onChange={(e) =>
              setOverdueThreshold(e.target.value ? Number(e.target.value) : undefined)
            }
            className="text-xs font-semibold px-3 py-2 bg-samsung-surface rounded-full border border-gray-200 text-samsung-black focus:outline-none"
          >
            <option value="">All Submission Ages</option>
            <option value="3">Pending &gt; 3 Days</option>
            <option value="7">Overdue &gt; 7 Days</option>
            <option value="14">Critical &gt; 14 Days</option>
          </select>
        </div>
      </div>

      {/* Data Table */}
      <DataTable
        columns={columns}
        data={filteredDocs}
        isLoading={loading}
        emptyTitle="Queue is clear"
        emptyDescription="All submitted employee documents have been reviewed and verified."
      />

      {/* Verify Confirmation Modal */}
      <Modal
        isOpen={!!verifyTarget}
        onClose={() => setVerifyTarget(null)}
        title="Approve & Verify Document"
        description={`Verify document for ${verifyTarget?.employee_name || verifyTarget?.employee_id}`}
        maxWidth="md"
      >
        <div className="space-y-4">
          <div className="p-4 bg-emerald-50 rounded-2xl border border-emerald-200">
            <p className="text-xs font-bold uppercase text-emerald-800">Verification Summary</p>
            <p className="text-sm font-semibold text-emerald-950 mt-1">
              {verifyTarget?.document_type_name}
            </p>
            <p className="text-xs text-emerald-700 font-mono mt-0.5">
              File: {verifyTarget?.file_name}
            </p>
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase text-samsung-grey mb-1.5">
              HR Verification Notes (Optional)
            </label>
            <textarea
              rows={3}
              value={verifyComments}
              onChange={(e) => setVerifyComments(e.target.value)}
              placeholder="e.g. Scans are clear, passport number matches employee record."
              className="w-full px-4 py-2.5 text-sm rounded-2xl border border-gray-200 focus:border-samsung-blue focus:outline-none"
            />
          </div>

          <div className="flex justify-end gap-3 pt-3">
            <Button
              variant="outline"
              onClick={() => setVerifyTarget(null)}
              disabled={isVerifying}
            >
              Cancel
            </Button>
            <Button
              variant="primary"
              onClick={handleConfirmVerify}
              isLoading={isVerifying}
              className="bg-emerald-600 hover:bg-emerald-700 text-white"
            >
              Confirm Verification
            </Button>
          </div>
        </div>
      </Modal>

      {/* Reject Modal */}
      <Modal
        isOpen={!!rejectTarget}
        onClose={() => setRejectTarget(null)}
        title="Reject Document Submission"
        description="Specify the reason why this document does not meet compliance standards."
        maxWidth="md"
      >
        <div className="space-y-4">
          <div className="p-4 bg-red-50 rounded-2xl border border-red-200">
            <p className="text-xs font-bold uppercase text-red-800">Document to Reject</p>
            <p className="text-sm font-semibold text-red-950 mt-1">
              {rejectTarget?.document_type_name} ({rejectTarget?.employee_id})
            </p>
            <p className="text-xs text-red-700 font-mono mt-0.5">
              File: {rejectTarget?.file_name}
            </p>
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase text-samsung-grey mb-1.5">
              Rejection Reason *
            </label>
            <select
              value={rejectionReason}
              onChange={(e) => setRejectionReason(e.target.value)}
              className="w-full px-4 py-2.5 text-sm rounded-2xl border border-gray-200 focus:border-samsung-blue focus:outline-none bg-white"
            >
              <option value="Illegible or blurry document">Illegible or blurry document</option>
              <option value="Document has expired">Document has expired</option>
              <option value="Wrong document category selected">Wrong document category selected</option>
              <option value="Missing official stamp or signature">Missing official stamp or signature</option>
              <option value="Name on document does not match record">Name on document does not match record</option>
              <option value="Incomplete pages">Incomplete pages</option>
              <option value="Other compliance defect">Other compliance defect</option>
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase text-samsung-grey mb-1.5">
              Detailed Instructions for Employee (Optional)
            </label>
            <textarea
              rows={3}
              value={rejectionComments}
              onChange={(e) => setRejectionComments(e.target.value)}
              placeholder="Provide clear guidance on what the employee should re-upload..."
              className="w-full px-4 py-2.5 text-sm rounded-2xl border border-gray-200 focus:border-samsung-blue focus:outline-none"
            />
          </div>

          <div className="flex justify-end gap-3 pt-3">
            <Button
              variant="outline"
              onClick={() => setRejectTarget(null)}
              disabled={isRejecting}
            >
              Cancel
            </Button>
            <Button
              variant="danger"
              onClick={handleConfirmReject}
              isLoading={isRejecting}
            >
              Confirm Rejection
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  );
};
