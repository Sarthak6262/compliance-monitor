import { apiClient } from './api.client';
import { ApiResponse, PaginatedResponse } from '../types/api.types';
import { Employee, CreateEmployeePayload, UpdateEmployeePayload } from '../types/employee.types';

export interface EmployeeFilters {
  query?: string;
  department?: string;
  status?: string;
  page?: number;
  per_page?: number;
}

export const employeeService = {
  async getEmployees(filters: EmployeeFilters = {}): Promise<PaginatedResponse<Employee>> {
    const params = new URLSearchParams();
    if (filters.query) params.append('query', filters.query);
    if (filters.department) params.append('department', filters.department);
    if (filters.status) params.append('status', filters.status);
    if (filters.page) params.append('page', String(filters.page));
    if (filters.per_page) params.append('per_page', String(filters.per_page));

    const response = await apiClient.get<PaginatedResponse<Employee>>(`/employees?${params.toString()}`);
    return response.data;
  },

  async getEmployeeById(id: string, includeDocuments = true): Promise<Employee> {
    const response = await apiClient.get<ApiResponse<Employee>>(
      `/employees/${id}?include_documents=${includeDocuments}`
    );
    return response.data.data;
  },

  async createEmployee(payload: CreateEmployeePayload): Promise<Employee> {
    const response = await apiClient.post<ApiResponse<Employee>>('/employees', payload);
    return response.data.data;
  },

  async updateEmployee(id: string, payload: UpdateEmployeePayload): Promise<Employee> {
    const response = await apiClient.put<ApiResponse<Employee>>(`/employees/${id}`, payload);
    return response.data.data;
  },

  async deactivateEmployee(id: string): Promise<Employee> {
    const response = await apiClient.delete<ApiResponse<Employee>>(`/employees/${id}`);
    return response.data.data;
  }
};
