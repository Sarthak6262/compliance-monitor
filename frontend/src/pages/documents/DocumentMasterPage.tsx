import React, { useState, useEffect, useCallback } from 'react';
import { Award, Plus, Search, Edit2, CheckCircle2, XCircle } from 'lucide-react';
import { documentService } from '../../services/document.service';
import { DocumentType, CreateDocumentTypePayload } from '../../types/document.types';
import { Button } from '../../components/common/Button';
import { Badge } from '../../components/common/Badge';
import { DataTable, Column } from '../../components/common/DataTable';
import { DocumentTypeModal } from './components/DocumentTypeModal';
import { toast } from 'sonner';

export const DocumentMasterPage: React.FC = () => {
  const [types, setTypes] = useState<DocumentType[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [mandatoryFilter, setMandatoryFilter] = useState('');
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingType, setEditingType] = useState<DocumentType | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const fetchDocumentTypes = useCallback(async () => {
    try {
      setLoading(true);
      const isMandatory = mandatoryFilter === 'true' ? true : mandatoryFilter === 'false' ? false : undefined;
      const data = await documentService.getDocumentTypes(undefined, isMandatory, searchQuery || undefined);
      setTypes(data);
    } catch (err: any) {
      toast.error(err.message || 'Failed to load master document types.');
    } finally {
      setLoading(false);
    }
  }, [searchQuery, mandatoryFilter]);

  useEffect(() => {
    const timer = setTimeout(() => {
      fetchDocumentTypes();
    }, 200);
    return () => clearTimeout(timer);
  }, [fetchDocumentTypes]);

  const handleCreateOrUpdate = async (data: CreateDocumentTypePayload) => {
    try {
      setIsSubmitting(true);
      if (editingType) {
        await documentService.updateDocumentType(editingType.id, data);
        toast.success(`Document requirement '${data.document_name}' updated.`);
      } else {
        await documentService.createDocumentType(data);
        toast.success(`Document requirement '${data.document_name}' created.`);
      }
      setIsModalOpen(false);
      setEditingType(null);
      await fetchDocumentTypes();
    } catch (err: any) {
      toast.error(err.message || 'Operation failed.');
      throw err;
    } finally {
      setIsSubmitting(false);
    }
  };

  const columns: Column<DocumentType>[] = [
    {
      header: 'Document Requirement',
      cell: (t) => (
        <div>
          <p className="font-bold text-black text-sm">{t.document_name}</p>
          <span className="text-[11px] font-medium text-neutral-400">ID #{t.id}</span>
        </div>
      ),
    },
    {
      header: 'Mandatory Policy',
      cell: (t) => (
        <Badge variant={t.mandatory ? 'danger' : 'neutral'}>
          {t.mandatory ? 'Mandatory Requirement' : 'Optional Support Doc'}
        </Badge>
      ),
    },
    {
      header: 'Validity Period',
      cell: (t) => (
        <span className="text-xs font-semibold text-neutral-700">
          {t.validity_period > 0 ? `${t.validity_period} Days` : 'Permanent (No Expiry)'}
        </span>
      ),
    },
    {
      header: 'Applicable To',
      cell: (t) => (
        <span className="text-xs font-mono font-semibold px-2 py-0.5 rounded bg-neutral-100 text-neutral-800">
          {t.applicable_to}
        </span>
      ),
    },
    {
      header: 'Status',
      align: 'center',
      cell: (t) => (
        <Badge variant={t.status === 'ACTIVE' ? 'success' : 'neutral'} dot>
          {t.status}
        </Badge>
      ),
    },
    {
      header: 'Actions',
      align: 'right',
      cell: (t) => (
        <button
          onClick={() => {
            setEditingType(t);
            setIsModalOpen(true);
          }}
          className="w-8 h-8 rounded-full bg-neutral-100 hover:bg-neutral-200 text-neutral-700 inline-flex items-center justify-center transition-colors"
          title="Edit Requirement"
        >
          <Edit2 className="w-3.5 h-3.5" />
        </button>
      ),
    },
  ];

  return (
    <div className="space-y-6 animate-in fade-in duration-300">
      {/* Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl sm:text-3xl font-extrabold text-black tracking-tight">
            Document Master Registry
          </h2>
          <p className="text-xs text-neutral-500 font-semibold tracking-wide uppercase mt-1">
            Configure Organizational Mandatory & Optional Document Policies
          </p>
        </div>

        <Button
          variant="primary"
          onClick={() => {
            setEditingType(null);
            setIsModalOpen(true);
          }}
          icon={<Plus className="w-4 h-4" />}
        >
          New Document Type
        </Button>
      </div>

      {/* Filter Bar */}
      <div className="samsung-card p-4 flex flex-col sm:flex-row items-center justify-between gap-3">
        <div className="relative flex-1 w-full">
          <Search className="w-4 h-4 absolute left-3.5 top-1/2 -translate-y-1/2 text-neutral-400" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search document types..."
            className="w-full bg-[#FAFAFC] text-sm text-black rounded-2xl border border-neutral-200 pl-10 pr-4 py-2.5 focus:outline-none focus:ring-2 focus:ring-samsung-blue/20"
          />
        </div>

        <select
          value={mandatoryFilter}
          onChange={(e) => setMandatoryFilter(e.target.value)}
          className="bg-[#FAFAFC] text-xs font-semibold text-black rounded-2xl border border-neutral-200 px-3.5 py-2.5 focus:outline-none focus:ring-2 focus:ring-samsung-blue/20 cursor-pointer w-full sm:w-auto"
        >
          <option value="">All Requirements</option>
          <option value="true">Mandatory Only</option>
          <option value="false">Optional Only</option>
        </select>
      </div>

      {/* Document Types Table */}
      <DataTable
        columns={columns}
        data={types}
        isLoading={loading}
        emptyTitle="No Document Types Found"
        emptyDescription="Create a new document type above to define workforce compliance rules."
      />

      {/* Modal */}
      <DocumentTypeModal
        isOpen={isModalOpen}
        onClose={() => {
          setIsModalOpen(false);
          setEditingType(null);
        }}
        onSubmit={handleCreateOrUpdate}
        initialData={editingType}
        isLoading={isSubmitting}
      />
    </div>
  );
};
