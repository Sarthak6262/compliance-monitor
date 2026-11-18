import { apiClient } from './api.client';
import { ApiResponse, PaginatedResponse } from '../types/api.types';
import { NotificationItem, ReminderSweepResult } from '../types/notification.types';

export const notificationService = {
  async getNotifications(
    employeeId?: string,
    status?: string,
    page = 1,
    perPage = 20
  ): Promise<PaginatedResponse<NotificationItem>> {
    const params = new URLSearchParams();
    if (employeeId) params.append('employee_id', employeeId);
    if (status) params.append('status', status);
    params.append('page', String(page));
    params.append('per_page', String(perPage));

    const response = await apiClient.get<PaginatedResponse<NotificationItem>>(
      `/notifications?${params.toString()}`
    );
    return response.data;
  },

  async markAsRead(notificationId: number): Promise<NotificationItem> {
    const response = await apiClient.put<ApiResponse<NotificationItem>>(
      `/notifications/${notificationId}/read`
    );
    return response.data.data;
  },

  async triggerReminderSweep(): Promise<ReminderSweepResult> {
    const response = await apiClient.post<ApiResponse<ReminderSweepResult>>(
      '/notifications/generate-reminders'
    );
    return response.data.data;
  }
};
