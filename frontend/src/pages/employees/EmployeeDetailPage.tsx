import React, { useEffect, useState, useCallback } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import {
  ArrowLeft,
  Mail,
  MapPin,
  Calendar,
  Briefcase,
  UserCheck,
  ShieldCheck,
  AlertCircle,
  FileCheck2,
  Upload,
  Download,
  Clock,
  FileText,
  AlertTriangle
} from 'lucide-react';
import { employeeService } from '../../services/employee.service';
import { documentService } from '../../services/document.service';
import { Employee } from '../../types/employee.types';
import { EmployeeDocument } from '../../types/document.types';
import { Button } from '../../components/common/Button';
import { Card } from '../../components/common/Card';
import { Badge } from '../../components/common/Badge';
import { DocumentUploadModal } from './components/DocumentUploadModal';
import { formatDate, formatFileSize, getComplianceTierColor, getVerificationStatusBadge } from '../../utils/formatters';
import { toast } from 'sonner';

export const EmployeeDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const [employee, setEmployee] = useState<Employee | null>(null);
  const [documents, setDocuments] = useState<EmployeeDocument[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<'documents' | 'compliance' | 'info'>('documents');
  const [isUploadModalOpen, setIsUploadModalOpen] = useState(false);
  const [defaultDocTypeId, setDefaultDocTypeId] = useState<number | undefined>(undefined);

  const fetchEmployeeData = useCallback(async () => {
    if (!id) return;
    try {
      setLoading(true);
      const data = await employeeService.getEmployeeById(id, true);
      setEmployee(data);
      if (data.documents) {
        setDocuments(data.documents);
      }
    } catch (err: any) {
      toast.error(err.message || 'Failed to load employee profile.');
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    fetchEmployeeData();
  }, [fetchEmployeeData]);

  const handleDownload = async (docId: number, filename: string) => {
    try {
      toast.info('Downloading file...');
      await documentService.downloadDocument(docId, filename);
    } catch (err: any) {
      toast.error(err.message || 'Download failed.');
    }
  };

  if (loading) {
    return (
      <div className="py-20 flex flex-col items-center justify-center space-y-4">
        <div className="w-10 h-10 rounded-full border-4 border-neutral-200 border-t-samsung-blue animate-spin" />
        <p className="text-xs text-neutral-400 font-semibold tracking-wider uppercase">Loading Employee Dossier...</p>
      </div>
    );
  }

  if (!employee) {
    return (
      <div className="text-center py-20">
        <h3 className="text-lg font-bold text-black">Employee Not Found</h3>
        <p className="text-xs text-neutral-500 mt-1 mb-4">No records exist for the specified identifier.</p>
        <Button variant="primary" onClick={() => navigate('/employees')}>
          Return to Directory
        </Button>
      </div>
    );
  }

  const compliance = employee.compliance;
  const score = compliance?.compliance_score ?? 0;
  const tier = compliance?.risk_classification ?? 'High Risk';
  const tierColor = getComplianceTierColor(tier);

  return (
    <div className="space-y-6 animate-in fade-in duration-300">
      {/* Back button & Action Bar */}
      <div className="flex items-center justify-between">
        <button
          onClick={() => navigate('/employees')}
          className="inline-flex items-center gap-2 text-xs font-bold text-neutral-600 hover:text-black transition-colors"
        >
          <ArrowLeft className="w-4 h-4" /> Back to Employee Directory
        </button>

        <Button
          variant="primary"
          size="sm"
          onClick={() => {
            setDefaultDocTypeId(undefined);
            setIsUploadModalOpen(true);
          }}
          icon={<Upload className="w-4 h-4" />}
        >
          Upload Document
        </Button>
      </div>

      {/* Main Profile Header Card */}
      <div className="samsung-card p-6 sm:p-8 flex flex-col lg:flex-row items-start lg:items-center justify-between gap-6">
        <div className="flex items-center gap-5">
          <div className="w-20 h-20 rounded-3xl bg-black text-white font-black text-2xl flex items-center justify-center shadow-samsung flex-shrink-0">
            {employee.employee_name.charAt(0)}
          </div>
          <div className="space-y-1">
            <div className="flex items-center gap-2.5 flex-wrap">
              <h2 className="text-2xl font-extrabold text-black tracking-tight">
                {employee.employee_name}
              </h2>
              <span className="font-mono text-xs font-bold px-2.5 py-0.5 rounded-lg bg-neutral-100 text-neutral-700">
                {employee.employee_id}
              </span>
              <Badge variant={employee.employment_status === 'ACTIVE' ? 'success' : 'neutral'} dot>
                {employee.employment_status}
              </Badge>
            </div>
            <p className="text-sm font-semibold text-neutral-700">
              {employee.designation} &bull; <span className="text-neutral-500">{employee.department}</span>
            </p>
            <div className="flex items-center gap-4 text-xs text-neutral-500 pt-1 flex-wrap font-medium">
              <span className="flex items-center gap-1.5">
                <Mail className="w-3.5 h-3.5" /> {employee.email}
              </span>
              {employee.location && (
                <span className="flex items-center gap-1.5">
                  <MapPin className="w-3.5 h-3.5" /> {employee.location}
                </span>
              )}
              <span className="flex items-center gap-1.5">
                <Calendar className="w-3.5 h-3.5" /> Joined {formatDate(employee.joining_date)}
              </span>
            </div>
          </div>
        </div>

        {/* Compliance Gauge Pill Box */}
        <div className="w-full lg:w-auto p-4 rounded-2xl bg-samsung-surface border border-neutral-100 flex items-center gap-6 justify-between lg:justify-start">
          <div>
            <span className="text-[10px] font-bold uppercase tracking-wider text-neutral-400 block">
              Compliance Status
            </span>
            <div className="flex items-baseline gap-2 mt-0.5">
              <span className="text-3xl font-extrabold text-black tracking-tight">{score}%</span>
              <span className={`text-xs font-bold px-2.5 py-0.5 rounded-full ${tierColor.bg} ${tierColor.text}`}>
                {tier}
              </span>
            </div>
            <span className="text-[11px] text-neutral-500 font-medium block mt-1">
              {compliance?.verified_mandatory_docs || 0} of {compliance?.total_mandatory_docs || 0} mandatory verified
            </span>
          </div>
        </div>
      </div>

      {/* Tabs Navigation */}
      <div className="flex items-center gap-2 border-b border-neutral-200">
        <button
          onClick={() => setActiveTab('documents')}
          className={`pb-3 px-4 text-xs font-bold tracking-tight transition-all relative ${
            activeTab === 'documents'
              ? 'text-black border-b-2 border-black'
              : 'text-neutral-500 hover:text-black'
          }`}
        >
          Submitted Documents ({documents.length})
        </button>
        <button
          onClick={() => setActiveTab('compliance')}
          className={`pb-3 px-4 text-xs font-bold tracking-tight transition-all relative ${
            activeTab === 'compliance'
              ? 'text-black border-b-2 border-black'
              : 'text-neutral-500 hover:text-black'
          }`}
        >
          Compliance & Action Items
        </button>
        <button
          onClick={() => setActiveTab('info')}
          className={`pb-3 px-4 text-xs font-bold tracking-tight transition-all relative ${
            activeTab === 'info'
              ? 'text-black border-b-2 border-black'
              : 'text-neutral-500 hover:text-black'
          }`}
        >
          Personnel Overview
        </button>
      </div>

      {/* Tab 1: Submitted Documents */}
      {activeTab === 'documents' && (
        <div className="space-y-4">
          {documents.length === 0 ? (
            <div className="samsung-card p-12 text-center">
              <FileText className="w-10 h-10 text-neutral-400 mx-auto mb-3" />
              <h4 className="text-sm font-bold text-black">No Documents Uploaded</h4>
              <p className="text-xs text-neutral-500 mt-1 mb-4">
                This employee currently has zero document submissions on file.
              </p>
              <Button
                variant="primary"
                size="sm"
                onClick={() => setIsUploadModalOpen(true)}
                icon={<Upload className="w-4 h-4" />}
              >
                Upload First Document
              </Button>
            </div>
          ) : (
            <div className="samsung-card overflow-hidden">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="bg-[#F8F9FA] border-b border-neutral-100 text-xs font-bold text-neutral-500 uppercase">
                    <th className="py-3 px-6">Document Type</th>
                    <th className="py-3 px-6">File Details</th>
                    <th className="py-3 px-6">Submitted</th>
                    <th className="py-3 px-6">Expiry Date</th>
                    <th className="py-3 px-6 text-center">Verification Status</th>
                    <th className="py-3 px-6 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-neutral-100 text-xs">
                  {documents.map((doc) => {
                    const badge = getVerificationStatusBadge(doc.verification_status);
                    return (
                      <tr key={doc.id} className="hover:bg-neutral-50/50 transition-colors">
                        <td className="py-4 px-6">
                          <p className="font-bold text-black text-sm">{doc.document_type_name}</p>
                          <span className="text-[11px] font-semibold text-neutral-400">
                            Version {doc.version} &bull; {doc.is_mandatory ? 'Mandatory' : 'Optional'}
                          </span>
                        </td>
                        <td className="py-4 px-6">
                          <p className="font-semibold text-neutral-900 truncate max-w-xs">{doc.file_name}</p>
                          <p className="text-[11px] text-neutral-400">
                            {doc.file_extension} &bull; {formatFileSize(doc.file_size)}
                          </p>
                        </td>
                        <td className="py-4 px-6 text-neutral-600">
                          {formatDate(doc.submission_date)}
                        </td>
                        <td className="py-4 px-6 text-neutral-600">
                          {doc.expiry_date ? formatDate(doc.expiry_date) : 'Permanent / N/A'}
                        </td>
                        <td className="py-4 px-6 text-center">
                          <span className={`inline-flex px-3 py-1 rounded-full font-bold text-[11px] ${badge.className}`}>
                            {badge.label}
                          </span>
                        </td>
                        <td className="py-4 px-6 text-right">
                          <Button
                            variant="secondary"
                            size="sm"
                            onClick={() => handleDownload(doc.id, doc.file_name)}
                            icon={<Download className="w-3.5 h-3.5" />}
                          >
                            Download
                          </Button>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {/* Tab 2: Compliance & Action Items */}
      {activeTab === 'compliance' && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Missing & Pending Summary */}
          <Card className="samsung-card space-y-4">
            <h3 className="text-base font-bold text-black tracking-tight flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 text-amber-500" /> Outstanding Action Items
            </h3>
            {compliance?.non_compliance_reasons && compliance.non_compliance_reasons.length > 0 ? (
              <ul className="space-y-2.5">
                {compliance.non_compliance_reasons.map((reason, idx) => (
                  <li
                    key={idx}
                    className="p-3.5 rounded-2xl bg-samsung-surface border border-neutral-100 flex items-start gap-3"
                  >
                    <div className="w-2 h-2 rounded-full bg-rose-500 mt-1.5 flex-shrink-0" />
                    <span className="text-xs font-semibold text-neutral-800 leading-relaxed">
                      {reason}
                    </span>
                  </li>
                ))}
              </ul>
            ) : (
              <div className="p-6 text-center">
                <ShieldCheck className="w-10 h-10 text-emerald-500 mx-auto mb-2" />
                <p className="text-xs font-bold text-black">100% Fully Compliant</p>
                <p className="text-xs text-neutral-400 mt-1">All applicable mandatory requirements are verified.</p>
              </div>
            )}
          </Card>

          {/* Compliance Metrics Summary */}
          <Card className="samsung-card space-y-4">
            <h3 className="text-base font-bold text-black tracking-tight">Compliance Score Breakdown</h3>
            <div className="space-y-3">
              <div className="flex justify-between items-center text-xs py-2 border-b border-neutral-100">
                <span className="text-neutral-500 font-medium">Total Applicable Mandatory Requirements</span>
                <span className="font-bold text-black">{compliance?.total_mandatory_docs || 0}</span>
              </div>
              <div className="flex justify-between items-center text-xs py-2 border-b border-neutral-100">
                <span className="text-neutral-500 font-medium">Verified Mandatory Documents</span>
                <span className="font-bold text-emerald-600">{compliance?.verified_mandatory_docs || 0}</span>
              </div>
              <div className="flex justify-between items-center text-xs py-2 border-b border-neutral-100">
                <span className="text-neutral-500 font-medium">Missing Mandatory Documents</span>
                <span className="font-bold text-rose-600">{compliance?.missing_docs_count || 0}</span>
              </div>
              <div className="flex justify-between items-center text-xs py-2 border-b border-neutral-100">
                <span className="text-neutral-500 font-medium">Expired Documents</span>
                <span className="font-bold text-rose-600">{compliance?.expired_docs_count || 0}</span>
              </div>
              <div className="flex justify-between items-center text-xs py-2">
                <span className="text-neutral-500 font-medium">Last Engine Recalculation</span>
                <span className="font-bold text-neutral-700">
                  {compliance?.last_calculated_at ? formatDate(compliance.last_calculated_at) : 'Never'}
                </span>
              </div>
            </div>
          </Card>
        </div>
      )}

      {/* Tab 3: Detailed Info */}
      {activeTab === 'info' && (
        <Card className="samsung-card">
          <h3 className="text-base font-bold text-black tracking-tight mb-4">Organizational Profile Details</h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6 text-xs">
            <div>
              <span className="text-neutral-400 font-medium block">Reporting Manager</span>
              <span className="font-bold text-black text-sm mt-0.5 block">{employee.manager || 'Not Assigned'}</span>
            </div>
            <div>
              <span className="text-neutral-400 font-medium block">Assigned Work Location</span>
              <span className="font-bold text-black text-sm mt-0.5 block">{employee.location || 'HQ'}</span>
            </div>
            <div>
              <span className="text-neutral-400 font-medium block">Record Registered Timestamp</span>
              <span className="font-bold text-black text-sm mt-0.5 block">{formatDate(employee.created_date)}</span>
            </div>
          </div>
        </Card>
      )}

      {/* Upload Modal */}
      <DocumentUploadModal
        isOpen={isUploadModalOpen}
        onClose={() => setIsUploadModalOpen(false)}
        employeeId={employee.employee_id}
        defaultDocumentTypeId={defaultDocTypeId}
        onSuccess={fetchEmployeeData}
      />
    </div>
  );
};
