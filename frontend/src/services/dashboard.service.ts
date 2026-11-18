import { apiClient } from './api.client';
import { ApiResponse } from '../types/api.types';
import { DashboardOverview, DepartmentMetric, ComplianceReportData } from '../types/dashboard.types';

export const dashboardService = {
  async getOverview(): Promise<DashboardOverview> {
    const response = await apiClient.get<ApiResponse<DashboardOverview>>('/dashboard/overview');
    return response.data.data;
  },

  async getDepartments(): Promise<DepartmentMetric[]> {
    const response = await apiClient.get<ApiResponse<DepartmentMetric[]>>('/dashboard/departments');
    return response.data.data;
  },

  async getReport(): Promise<ComplianceReportData> {
    const response = await apiClient.get<ApiResponse<ComplianceReportData>>('/dashboard/report');
    return response.data.data;
  },

  async exportCsv(): Promise<void> {
    const response = await apiClient.get('/dashboard/export-csv', {
      responseType: 'blob',
    });

    const blob = new Blob([response.data], { type: 'text/csv;charset=utf-8;' });
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `compliance_report_${new Date().toISOString().slice(0, 10)}.csv`);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
  }
};
