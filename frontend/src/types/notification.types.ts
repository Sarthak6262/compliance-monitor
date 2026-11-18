export type NotificationType =
  | 'MISSING_DOCUMENT'
  | 'EXPIRED_DOCUMENT'
  | 'EXPIRING_DOCUMENT'
  | 'REJECTED_DOCUMENT'
  | 'PENDING_VERIFICATION';

export type NotificationStatus = 'UNREAD' | 'READ' | 'DISMISSED';

export interface NotificationItem {
  id: number;
  employee_id: string;
  document_id?: number | null;
  document_type_id?: number | null;
  notification_type: NotificationType;
  title: string;
  message: string;
  action_required: string;
  status: NotificationStatus;
  due_date?: string | null;
  created_at: string;
  read_at?: string | null;
}

export interface ReminderSweepResult {
  total_generated: number;
  missing_reminders: number;
  expired_reminders: number;
  expiring_reminders: number;
  pending_reminders: number;
}
