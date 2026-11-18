import { Employee } from './employee.types';
import { EmployeeDocument } from './document.types';

export interface ComplianceSummary {
  total_employees: number;
  fully_compliant: number;
  partially_compliant: number;
  high_risk: number;
  missing_documents: number;
  expired_documents: number;
  expiring_soon_documents: number;
  pending_verification: number;
}

export interface ExpiredEmployeeItem {
  employee: Employee;
  compliance_score: number;
  expired_documents: EmployeeDocument[];
}

export interface ExpiringEmployeeItem {
  employee: Employee;
  compliance_score: number;
  expiring_documents: EmployeeDocument[];
}

export interface MissingEmployeeItem {
  employee: Employee;
  compliance_score: number;
  missing_documents_count: number;
  reasons: string[];
}
