export type DocumentVerificationStatus =
  | 'NOT_SUBMITTED'
  | 'SUBMITTED'
  | 'UNDER_REVIEW'
  | 'VERIFIED'
  | 'REJECTED'
  | 'EXPIRED';

export interface DocumentType {
  id: number;
  document_name: string;
  mandatory: boolean;
  validity_period: number;
  applicable_to: string;
  status: 'ACTIVE' | 'INACTIVE';
  created_date?: string;
  updated_date?: string;
}

export interface VerificationHistory {
  id: number;
  document_id: number;
  action: 'REVIEW_STARTED' | 'VERIFIED' | 'REJECTED';
  rejection_reason?: string | null;
  reviewer_id: string;
  reviewer_role: string;
  comments?: string | null;
  verified_at: string;
}

export interface EmployeeDocument {
  id: number;
  employee_id: string;
  employee_name?: string;
  department?: string;
  document_type_id: number;
  document_type_name?: string;
  is_mandatory?: boolean;
  file_name: string;
  file_extension: string;
  file_size: number;
  submission_date: string;
  expiry_date?: string | null;
  verification_status: DocumentVerificationStatus;
  version: number;
  is_active: boolean;
  created_date?: string;
  updated_date?: string;
  verification_history?: VerificationHistory[];
}

export interface CreateDocumentTypePayload {
  document_name: string;
  mandatory: boolean;
  validity_period: number;
  applicable_to: string;
  status: 'ACTIVE' | 'INACTIVE';
}
