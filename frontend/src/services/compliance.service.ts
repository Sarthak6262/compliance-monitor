import { apiClient } from './api.client';
import { ApiResponse } from '../types/api.types';
import {
  ComplianceSummary,
  ExpiredEmployeeItem,
  ExpiringEmployeeItem,
  MissingEmployeeItem
} from '../types/compliance.types';
import { EmployeeComplianceSummary } from '../types/employee.types';

export const complianceService = {
  async getSummary(): Promise<ComplianceSummary> {
    const response = await apiClient.get<ApiResponse<ComplianceSummary>>('/compliance/summary');
    return response.data.data;
  },

  async getEmployeeCompliance(employeeId: string): Promise<EmployeeComplianceSummary> {
    const response = await apiClient.get<ApiResponse<EmployeeComplianceSummary>>(
      `/compliance/employee/${employeeId}`
    );
    return response.data.data;
  },

  async getExpiredDocuments(): Promise<ExpiredEmployeeItem[]> {
    const response = await apiClient.get<ApiResponse<ExpiredEmployeeItem[]>>('/compliance/expired');
    return response.data.data;
  },

  async getExpiringDocuments(windowDays = 30): Promise<ExpiringEmployeeItem[]> {
    const response = await apiClient.get<ApiResponse<ExpiringEmployeeItem[]>>(
      `/compliance/expiring?window_days=${windowDays}`
    );
    return response.data.data;
  },

  async getMissingDocuments(department?: string): Promise<MissingEmployeeItem[]> {
    const params = new URLSearchParams();
    if (department) params.append('department', department);

    const response = await apiClient.get<ApiResponse<MissingEmployeeItem[]>>(
      `/compliance/missing?${params.toString()}`
    );
    return response.data.data;
  },

  async recalculateAll(): Promise<{ evaluated_employees: number }> {
    const response = await apiClient.post<ApiResponse<{ evaluated_employees: number }>>(
      '/compliance/recalculate'
    );
    return response.data.data;
  }
};
