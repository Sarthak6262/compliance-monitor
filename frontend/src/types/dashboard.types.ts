export interface DashboardOverview {
  total_employees: number;
  fully_compliant_employees: number;
  partially_compliant_employees: number;
  high_risk_employees: number;
  average_compliance_score: number;
  missing_documents: number;
  expired_documents: number;
  expiring_documents: number;
  pending_verification: number;
}

export interface DepartmentMetric {
  department_name: string;
  total_employees: number;
  compliant_employees: number;
  non_compliant_employees: number;
  average_compliance_score: number;
  total_missing_documents: number;
}

export interface ComplianceReportData {
  summary_text: string;
  overview: DashboardOverview;
  department_breakdown: DepartmentMetric[];
}
