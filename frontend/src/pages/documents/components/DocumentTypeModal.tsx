import React, { useEffect, useState } from 'react';
import { Modal } from '../../../components/common/Modal';
import { Button } from '../../../components/common/Button';
import { Input } from '../../../components/common/Input';
import { Select } from '../../../components/common/Select';
import { DocumentType, CreateDocumentTypePayload } from '../../../types/document.types';

export interface DocumentTypeModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSubmit: (data: CreateDocumentTypePayload) => Promise<void>;
  initialData?: DocumentType | null;
  isLoading?: boolean;
}

export const DocumentTypeModal: React.FC<DocumentTypeModalProps> = ({
  isOpen,
  onClose,
  onSubmit,
  initialData,
  isLoading = false,
}) => {
  const isEditing = Boolean(initialData);

  const [documentName, setDocumentName] = useState('');
  const [mandatory, setMandatory] = useState(true);
  const [validityPeriod, setValidityPeriod] = useState(0);
  const [applicableTo, setApplicableTo] = useState('ALL');
  const [status, setStatus] = useState<'ACTIVE' | 'INACTIVE'>('ACTIVE');
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (initialData) {
      setDocumentName(initialData.document_name);
      setMandatory(initialData.mandatory);
      setValidityPeriod(initialData.validity_period || 0);
      setApplicableTo(initialData.applicable_to || 'ALL');
      setStatus(initialData.status);
    } else {
      setDocumentName('');
      setMandatory(true);
      setValidityPeriod(0);
      setApplicableTo('ALL');
      setStatus('ACTIVE');
    }
    setError(null);
  }, [initialData, isOpen]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!documentName.trim()) {
      setError('Document name is required.');
      return;
    }
    if (validityPeriod < 0) {
      setError('Validity period cannot be negative.');
      return;
    }

    try {
      await onSubmit({
        document_name: documentName.trim(),
        mandatory,
        validity_period: Number(validityPeriod),
        applicable_to: applicableTo,
        status,
      });
      onClose();
    } catch (err: any) {
      setError(err.message || 'Operation failed.');
    }
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title={isEditing ? `Edit Document Type (${initialData?.document_name})` : 'New Master Document Requirement'}
      description="Define mandatory or optional compliance document criteria for personnel onboarding."
      maxWidth="md"
    >
      <form onSubmit={handleSubmit} className="space-y-4 pt-1">
        {error && (
          <div className="p-3 rounded-2xl bg-rose-50 text-rose-700 text-xs font-semibold">
            {error}
          </div>
        )}

        <Input
          label="Document Name"
          placeholder="e.g. Passport Copy, Address Proof"
          value={documentName}
          onChange={(e) => setDocumentName(e.target.value)}
          required
        />

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <Input
            label="Validity Period (Days)"
            type="number"
            min="0"
            placeholder="0 = Permanent (no expiry)"
            value={validityPeriod}
            onChange={(e) => setValidityPeriod(Number(e.target.value))}
            hint="Set 0 if document does not expire"
            required
          />

          <Select
            label="Applicable Personnel"
            options={[
              { label: 'All Employees (ALL)', value: 'ALL' },
              { label: 'Active Employees Only', value: 'ACTIVE' },
              { label: 'Probation Staff', value: 'PROBATION' },
            ]}
            value={applicableTo}
            onChange={(e) => setApplicableTo(e.target.value)}
          />
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <Select
            label="Requirement Status"
            options={[
              { label: 'Active', value: 'ACTIVE' },
              { label: 'Inactive / Archived', value: 'INACTIVE' },
            ]}
            value={status}
            onChange={(e) => setStatus(e.target.value as any)}
          />

          <div className="flex flex-col justify-center pt-2">
            <label className="flex items-center gap-2.5 cursor-pointer">
              <input
                type="checkbox"
                checked={mandatory}
                onChange={(e) => setMandatory(e.target.checked)}
                className="w-4 h-4 rounded text-black focus:ring-0 cursor-pointer"
              />
              <span className="text-xs font-bold text-neutral-800">
                Mandatory for Compliance Score
              </span>
            </label>
            <p className="text-[11px] text-neutral-400 mt-0.5">
              Unverified mandatory documents will flag employees as non-compliant.
            </p>
          </div>
        </div>

        <div className="flex items-center justify-end gap-3 pt-4 border-t border-neutral-100">
          <Button variant="secondary" size="md" type="button" onClick={onClose} disabled={isLoading}>
            Cancel
          </Button>
          <Button variant="primary" size="md" type="submit" isLoading={isLoading}>
            {isEditing ? 'Save Changes' : 'Create Document Type'}
          </Button>
        </div>
      </form>
    </Modal>
  );
};
