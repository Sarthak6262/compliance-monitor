export type EmploymentStatus = 'ACTIVE' | 'INACTIVE' | 'PROBATION' | 'TERMINATED' | 'ON_LEAVE';

export interface EmployeeComplianceSummary {
  id?: number;
  compliance_score: number;
  risk_classification: 'Fully Compliant' | 'Partially Compliant' | 'High Risk';
  total_mandatory_docs?: number;
  verified_mandatory_docs?: number;
  missing_docs_count?: number;
  expired_docs_count?: number;
  expiring_docs_count?: number;
  rejected_docs_count?: number;
  non_compliance_reasons?: string[];
  last_calculated_at?: string;
}

export interface Employee {
  id: number;
  employee_id: string;
  employee_name: string;
  email: string;
  department: string;
  designation: string;
  joining_date: string;
  employment_status: EmploymentStatus;
  location?: string | null;
  manager?: string | null;
  created_date?: string;
  updated_date?: string;
  compliance?: EmployeeComplianceSummary | null;
  documents_count?: number;
  documents?: any[];
}

export interface CreateEmployeePayload {
  employee_id: string;
  employee_name: string;
  email: string;
  department: string;
  designation: string;
  joining_date: string;
  employment_status?: EmploymentStatus;
  location?: string;
  manager?: string;
}

export interface UpdateEmployeePayload {
  employee_name?: string;
  email?: string;
  department?: string;
  designation?: string;
  joining_date?: string;
  employment_status?: EmploymentStatus;
  location?: string;
  manager?: string;
}
