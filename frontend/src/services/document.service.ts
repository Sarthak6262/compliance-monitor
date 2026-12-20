import { apiClient } from './api.client';
import { ApiResponse } from '../types/api.types';
import { DocumentType, EmployeeDocument, CreateDocumentTypePayload } from '../types/document.types';

export const documentService = {
  // Document Types Registry
  async getDocumentTypes(status?: string, mandatory?: boolean, query?: string): Promise<DocumentType[]> {
    const params = new URLSearchParams();
    if (status) params.append('status', status);
    if (mandatory !== undefined) params.append('mandatory', String(mandatory));
    if (query) params.append('query', query);

    const response = await apiClient.get<ApiResponse<DocumentType[]>>(`/document-types?${params.toString()}`);
    return response.data.data;
  },

  async createDocumentType(payload: CreateDocumentTypePayload): Promise<DocumentType> {
    const response = await apiClient.post<ApiResponse<DocumentType>>('/document-types', payload);
    return response.data.data;
  },

  async updateDocumentType(id: number, payload: Partial<CreateDocumentTypePayload>): Promise<DocumentType> {
    const response = await apiClient.put<ApiResponse<DocumentType>>(`/document-types/${id}`, payload);
    return response.data.data;
  },

  // Employee Documents
  async submitDocument(
    employeeId: string,
    documentTypeId: number,
    file: File,
    expiryDate?: string
  ): Promise<EmployeeDocument> {
    const formData = new FormData();
    formData.append('document_type_id', String(documentTypeId));
    formData.append('file', file);
    if (expiryDate) {
      formData.append('expiry_date', expiryDate);
    }

    const response = await apiClient.post<ApiResponse<EmployeeDocument>>(
      `/employees/${employeeId}/documents`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    );
    return response.data.data;
  },

  async getEmployeeDocuments(employeeId: string, status?: string): Promise<EmployeeDocument[]> {
    const params = new URLSearchParams();
    if (status) params.append('status', status);

    const response = await apiClient.get<ApiResponse<EmployeeDocument[]>>(
      `/employees/${employeeId}/documents?${params.toString()}`
    );
    return response.data.data;
  },

  async getAllDocuments(params?: {
    status?: string;
    employee_id?: string;
    document_type_id?: number;
    query?: string;
  }): Promise<EmployeeDocument[]> {
    const searchParams = new URLSearchParams();
    if (params?.status) searchParams.append('status', params.status);
    if (params?.employee_id) searchParams.append('employee_id', params.employee_id);
    if (params?.document_type_id) searchParams.append('document_type_id', String(params.document_type_id));
    if (params?.query) searchParams.append('query', params.query);

    const response = await apiClient.get<ApiResponse<EmployeeDocument[]>>(
      `/documents?${searchParams.toString()}`
    );
    return response.data.data;
  },

  async getDocumentDetails(documentId: number): Promise<EmployeeDocument> {
    const response = await apiClient.get<ApiResponse<EmployeeDocument>>(`/documents/${documentId}`);
    return response.data.data;
  },

  async updateDocumentMetadata(documentId: number, expiryDate: string): Promise<EmployeeDocument> {
    const response = await apiClient.put<ApiResponse<EmployeeDocument>>(`/documents/${documentId}`, {
      expiry_date: expiryDate,
    });
    return response.data.data;
  },

  async downloadDocument(documentId: number, filename = 'document.pdf'): Promise<void> {
    const response = await apiClient.get(`/documents/${documentId}/download`, {
      responseType: 'blob',
    });

    const contentType = response.headers['content-type'] ? String(response.headers['content-type']) : 'application/octet-stream';
    const blob = new Blob([response.data], {
      type: contentType,
    });
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', filename);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
  },

  async getDocumentBlobUrl(documentId: number): Promise<string> {
    const response = await apiClient.get(`/documents/${documentId}/download`, {
      responseType: 'blob',
    });
    const contentType = response.headers['content-type'] ? String(response.headers['content-type']) : 'application/pdf';
    const blob = new Blob([response.data], {
      type: contentType,
    });
    return window.URL.createObjectURL(blob);
  }
};
