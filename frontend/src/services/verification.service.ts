import { apiClient } from './api.client';
import { ApiResponse } from '../types/api.types';
import { EmployeeDocument } from '../types/document.types';

export const verificationService = {
  async getPendingDocuments(thresholdDays?: number): Promise<EmployeeDocument[]> {
    const params = new URLSearchParams();
    if (thresholdDays !== undefined) params.append('threshold_days', String(thresholdDays));

    const response = await apiClient.get<ApiResponse<EmployeeDocument[]>>(
      `/documents/pending?${params.toString()}`
    );
    return response.data.data;
  },

  async startReview(documentId: number): Promise<EmployeeDocument> {
    const response = await apiClient.put<ApiResponse<EmployeeDocument>>(
      `/documents/${documentId}/review`
    );
    return response.data.data;
  },

  async verifyDocument(documentId: number, comments?: string): Promise<EmployeeDocument> {
    const response = await apiClient.put<ApiResponse<EmployeeDocument>>(
      `/documents/${documentId}/verify`,
      { comments }
    );
    return response.data.data;
  },

  async rejectDocument(documentId: number, rejectionReason: string, comments?: string): Promise<EmployeeDocument> {
    const response = await apiClient.put<ApiResponse<EmployeeDocument>>(
      `/documents/${documentId}/reject`,
      { rejection_reason: rejectionReason, comments }
    );
    return response.data.data;
  }
};
