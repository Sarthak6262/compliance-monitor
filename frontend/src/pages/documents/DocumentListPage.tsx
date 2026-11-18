import React, { useState, useEffect } from 'react';
import {
  FolderOpen,
  Search,
  Download,
  Eye,
  FileText,
  Clock,
  CheckCircle,
  XCircle,
  AlertCircle
} from 'lucide-react';
import { documentService } from '../../services/document.service';
import { verificationService } from '../../services/verification.service';
import { EmployeeDocument } from '../../types/document.types';
import { Button } from '../../components/common/Button';
import { DataTable, Column } from '../../components/common/DataTable';
import { formatDate, formatFileSize, getVerificationStatusBadge } from '../../utils/formatters';
import { Modal } from '../../components/common/Modal';
import { toast } from 'sonner';

export const DocumentListPage: React.FC = () => {
  const [documents, setDocuments] = useState<EmployeeDocument[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [selectedDoc, setSelectedDoc] = useState<EmployeeDocument | null>(null);

  const fetchDocuments = async () => {
    try {
      setLoading(true);
      // Fetch pending and active documents
      const pending = await verificationService.getPendingDocuments();
      setDocuments(pending);
    } catch (err: any) {
      toast.error(err.message || 'Failed to load documents.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDocuments();
  }, []);

  const handleDownload = async (docId: number, filename: string) => {
    try {
      toast.info('Downloading document...');
      await documentService.downloadDocument(docId, filename);
    } catch (err: any) {
      toast.error(err.message || 'Download failed.');
    }
  };

  const handleViewDetails = async (docId: number) => {
    try {
      const details = await documentService.getDocumentDetails(docId);
      setSelectedDoc(details);
    } catch (err: any) {
      toast.error(err.message || 'Failed to retrieve document details.');
    }
  };

  const filteredDocs = documents.filter((doc) => {
    const matchesSearch =
      doc.employee_id.toLowerCase().includes(searchQuery.toLowerCase()) ||
      doc.file_name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      (doc.employee_name && doc.employee_name.toLowerCase().includes(searchQuery.toLowerCase()));
    const matchesStatus = statusFilter ? doc.verification_status === statusFilter : true;
    return matchesSearch && matchesStatus;
  });

  const columns: Column<EmployeeDocument>[] = [
    {
      header: 'Employee',
      cell: (doc) => (
        <div>
          <p className="font-bold text-black text-sm">{doc.employee_name || doc.employee_id}</p>
          <span className="font-mono text-[11px] font-semibold text-neutral-400">{doc.employee_id}</span>
        </div>
      ),
    },
    {
      header: 'Document Type',
      cell: (doc) => (
        <div>
          <p className="font-semibold text-neutral-900 text-xs">{doc.document_type_name}</p>
          <span className="text-[11px] text-neutral-400">
            {doc.is_mandatory ? 'Mandatory' : 'Optional'} &bull; v{doc.version}
          </span>
        </div>
      ),
    },
    {
      header: 'File Name',
      cell: (doc) => (
        <div className="max-w-xs truncate">
          <p className="font-medium text-neutral-800 text-xs truncate">{doc.file_name}</p>
          <span className="text-[10px] text-neutral-400 uppercase">
            {doc.file_extension} &bull; {formatFileSize(doc.file_size)}
          </span>
        </div>
      ),
    },
    {
      header: 'Submission Date',
      cell: (doc) => <span className="text-xs text-neutral-600">{formatDate(doc.submission_date)}</span>,
    },
    {
      header: 'Expiry Date',
      cell: (doc) => (
        <span className="text-xs text-neutral-600">
          {doc.expiry_date ? formatDate(doc.expiry_date) : 'Permanent'}
        </span>
      ),
    },
    {
      header: 'Status',
      align: 'center',
      cell: (doc) => {
        const badge = getVerificationStatusBadge(doc.verification_status);
        return (
          <span className={`inline-flex px-3 py-1 rounded-full font-bold text-[11px] ${badge.className}`}>
            {badge.label}
          </span>
        );
      },
    },
    {
      header: 'Actions',
      align: 'right',
      cell: (doc) => (
        <div className="flex items-center justify-end gap-1.5">
          <button
            onClick={() => handleViewDetails(doc.id)}
            className="w-8 h-8 rounded-full bg-neutral-100 hover:bg-neutral-200 text-neutral-700 flex items-center justify-center transition-colors"
            title="Inspect Details"
          >
            <Eye className="w-3.5 h-3.5" />
          </button>
          <button
            onClick={() => handleDownload(doc.id, doc.file_name)}
            className="w-8 h-8 rounded-full bg-neutral-100 hover:bg-neutral-200 text-neutral-700 flex items-center justify-center transition-colors"
            title="Download File"
          >
            <Download className="w-3.5 h-3.5" />
          </button>
        </div>
      ),
    },
  ];

  return (
    <div className="space-y-6 animate-in fade-in duration-300">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl sm:text-3xl font-extrabold text-black tracking-tight">
            Document Repository
          </h2>
          <p className="text-xs text-neutral-500 font-semibold tracking-wide uppercase mt-1">
            Centralized Document Vault & Status Registry
          </p>
        </div>
      </div>

      {/* Filter and Search */}
      <div className="samsung-card p-4 flex flex-col sm:flex-row items-center justify-between gap-3">
        <div className="relative flex-1 w-full">
          <Search className="w-4 h-4 absolute left-3.5 top-1/2 -translate-y-1/2 text-neutral-400" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search by Employee ID, Name, or File..."
            className="w-full bg-[#FAFAFC] text-sm text-black rounded-2xl border border-neutral-200 pl-10 pr-4 py-2.5 focus:outline-none focus:ring-2 focus:ring-samsung-blue/20"
          />
        </div>

        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="bg-[#FAFAFC] text-xs font-semibold text-black rounded-2xl border border-neutral-200 px-3.5 py-2.5 focus:outline-none focus:ring-2 focus:ring-samsung-blue/20 cursor-pointer w-full sm:w-auto"
        >
          <option value="">All Verification Statuses</option>
          <option value="SUBMITTED">Submitted</option>
          <option value="UNDER_REVIEW">Under Review</option>
          <option value="VERIFIED">Verified</option>
          <option value="REJECTED">Rejected</option>
          <option value="EXPIRED">Expired</option>
        </select>
      </div>

      {/* Data Table */}
      <DataTable
        columns={columns}
        data={filteredDocs}
        isLoading={loading}
        emptyTitle="No Documents Found"
        emptyDescription="There are currently no active document submissions matching your search."
      />

      {/* Document Details Modal */}
      {selectedDoc && (
        <Modal
          isOpen={Boolean(selectedDoc)}
          onClose={() => setSelectedDoc(null)}
          title={`Document Details: ${selectedDoc.file_name}`}
          description={`Employee ID: ${selectedDoc.employee_id}`}
          maxWidth="lg"
        >
          <div className="space-y-4 pt-1">
            <div className="p-4 rounded-2xl bg-samsung-surface border border-neutral-100 grid grid-cols-2 gap-4 text-xs">
              <div>
                <span className="text-neutral-400 font-medium block">Document Type</span>
                <span className="font-bold text-black mt-0.5 block">{selectedDoc.document_type_name}</span>
              </div>
              <div>
                <span className="text-neutral-400 font-medium block">Verification Status</span>
                <span className="font-bold text-black mt-0.5 block">{selectedDoc.verification_status}</span>
              </div>
              <div>
                <span className="text-neutral-400 font-medium block">Submission Date</span>
                <span className="font-semibold text-neutral-800 mt-0.5 block">{formatDate(selectedDoc.submission_date)}</span>
              </div>
              <div>
                <span className="text-neutral-400 font-medium block">Expiry Date</span>
                <span className="font-semibold text-neutral-800 mt-0.5 block">
                  {selectedDoc.expiry_date ? formatDate(selectedDoc.expiry_date) : 'Permanent'}
                </span>
              </div>
            </div>

            {/* Verification History Timeline */}
            <div>
              <h4 className="text-xs font-bold uppercase tracking-wider text-neutral-400 mb-3">
                Verification Audit History
              </h4>
              {selectedDoc.verification_history && selectedDoc.verification_history.length > 0 ? (
                <div className="space-y-2.5">
                  {selectedDoc.verification_history.map((h) => (
                    <div key={h.id} className="p-3.5 rounded-2xl bg-[#FAFAFC] border border-neutral-100 text-xs">
                      <div className="flex items-center justify-between">
                        <span className="font-bold text-black">{h.action}</span>
                        <span className="text-[11px] text-neutral-400">{formatDate(h.verified_at)}</span>
                      </div>
                      <p className="text-neutral-600 mt-1">
                        By <span className="font-semibold text-neutral-900">{h.reviewer_id}</span> ({h.reviewer_role})
                      </p>
                      {h.rejection_reason && (
                        <p className="text-rose-600 font-semibold mt-1">Reason: {h.rejection_reason}</p>
                      )}
                      {h.comments && <p className="text-neutral-500 italic mt-0.5">"{h.comments}"</p>}
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-xs text-neutral-400 italic">No verification history recorded yet.</p>
              )}
            </div>

            <div className="flex items-center justify-end gap-3 pt-4 border-t border-neutral-100">
              <Button variant="secondary" size="sm" onClick={() => setSelectedDoc(null)}>
                Close
              </Button>
              <Button
                variant="primary"
                size="sm"
                onClick={() => handleDownload(selectedDoc.id, selectedDoc.file_name)}
                icon={<Download className="w-3.5 h-3.5" />}
              >
                Download Document
              </Button>
            </div>
          </div>
        </Modal>
      )}
    </div>
  );
};
