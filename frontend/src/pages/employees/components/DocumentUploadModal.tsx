import React, { useState, useEffect } from 'react';
import { Modal } from '../../../components/common/Modal';
import { Button } from '../../../components/common/Button';
import { Select } from '../../../components/common/Select';
import { Input } from '../../../components/common/Input';
import { documentService } from '../../../services/document.service';
import { DocumentType } from '../../../types/document.types';
import { UploadCloud, File, AlertCircle } from 'lucide-react';
import { toast } from 'sonner';

export interface DocumentUploadModalProps {
  isOpen: boolean;
  onClose: () => void;
  employeeId: string;
  defaultDocumentTypeId?: number;
  onSuccess: () => void;
}

export const DocumentUploadModal: React.FC<DocumentUploadModalProps> = ({
  isOpen,
  onClose,
  employeeId,
  defaultDocumentTypeId,
  onSuccess,
}) => {
  const [types, setTypes] = useState<DocumentType[]>([]);
  const [selectedTypeId, setSelectedTypeId] = useState<string>('');
  const [file, setFile] = useState<File | null>(null);
  const [expiryDate, setExpiryDate] = useState<string>('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (isOpen) {
      documentService
        .getDocumentTypes('ACTIVE')
        .then((data) => {
          setTypes(data);
          if (defaultDocumentTypeId) {
            setSelectedTypeId(String(defaultDocumentTypeId));
          } else if (data.length > 0) {
            setSelectedTypeId(String(data[0].id));
          }
        })
        .catch(() => {
          toast.error('Failed to load document types.');
        });
      setFile(null);
      setExpiryDate('');
      setError(null);
    }
  }, [isOpen, defaultDocumentTypeId]);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selected = e.target.files?.[0];
    if (!selected) return;

    // Validate size (16MB max)
    if (selected.size > 16 * 1024 * 1024) {
      setError('File size exceeds the 16MB enterprise limit.');
      setFile(null);
      return;
    }

    const allowed = ['application/pdf', 'image/jpeg', 'image/png', 'image/jpg'];
    if (!allowed.includes(selected.type) && !selected.name.match(/\.(pdf|jpg|jpeg|png)$/i)) {
      setError('Unsupported file type. Please provide a PDF, PNG, or JPG document.');
      setFile(null);
      return;
    }

    setError(null);
    setFile(selected);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedTypeId) {
      setError('Please select a document type.');
      return;
    }
    if (!file) {
      setError('Please select a document file to upload.');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      await documentService.submitDocument(
        employeeId,
        Number(selectedTypeId),
        file,
        expiryDate || undefined
      );
      toast.success('Document uploaded and submitted for HR review successfully!');
      onSuccess();
      onClose();
    } catch (err: any) {
      setError(err.message || 'Failed to upload document.');
      toast.error('Document submission failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Upload Compliance Document"
      description={`Submit a verified document copy for personnel ID: ${employeeId}`}
      maxWidth="md"
    >
      <form onSubmit={handleSubmit} className="space-y-4 pt-1">
        {error && (
          <div className="p-3.5 rounded-2xl bg-rose-50 border border-rose-200 text-rose-700 text-xs font-semibold flex items-center gap-2">
            <AlertCircle className="w-4 h-4 flex-shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <Select
          label="Document Requirement"
          options={types.map((t) => ({
            label: `${t.document_name} ${t.mandatory ? '(Mandatory)' : '(Optional)'}`,
            value: t.id,
          }))}
          value={selectedTypeId}
          onChange={(e) => setSelectedTypeId(e.target.value)}
          required
        />

        {/* Drag and Drop Zone */}
        <div className="space-y-1.5">
          <label className="block text-xs font-semibold text-neutral-700 tracking-tight">
            Document File (PDF, PNG, JPG &le; 16MB) <span className="text-rose-500">*</span>
          </label>
          <div className="relative border-2 border-dashed border-neutral-200 hover:border-samsung-blue rounded-3xl p-6 text-center transition-colors bg-[#FAFAFC]">
            <input
              type="file"
              accept=".pdf,.png,.jpg,.jpeg"
              onChange={handleFileChange}
              className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
            />
            <div className="flex flex-col items-center justify-center space-y-2 pointer-events-none">
              <div className="w-10 h-10 rounded-full bg-white shadow-samsung-sm text-neutral-600 flex items-center justify-center">
                {file ? <File className="w-5 h-5 text-samsung-blue" /> : <UploadCloud className="w-5 h-5" />}
              </div>
              {file ? (
                <div>
                  <p className="text-xs font-bold text-black">{file.name}</p>
                  <p className="text-[11px] text-neutral-400 font-medium">
                    {(file.size / 1024).toFixed(1)} KB
                  </p>
                </div>
              ) : (
                <div>
                  <p className="text-xs font-bold text-black">
                    Drag and drop file here, or <span className="text-samsung-blue underline">browse</span>
                  </p>
                  <p className="text-[11px] text-neutral-400 font-medium mt-0.5">
                    Binary magic bytes are verified on server
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>

        <Input
          label="Document Expiry Date (Optional)"
          type="date"
          value={expiryDate}
          onChange={(e) => setExpiryDate(e.target.value)}
          hint="If document has fixed validity (e.g. Passport, Police Verification)"
        />

        <div className="flex items-center justify-end gap-3 pt-4 border-t border-neutral-100">
          <Button variant="secondary" size="md" type="button" onClick={onClose} disabled={loading}>
            Cancel
          </Button>
          <Button variant="primary" size="md" type="submit" isLoading={loading}>
            Upload & Submit
          </Button>
        </div>
      </form>
    </Modal>
  );
};
