import React, { useState, useEffect } from 'react';
import {
  Bell,
  CheckCircle,
  Clock,
  AlertTriangle,
  FileX,
  FileCheck,
  Check,
  RotateCw,
  ArrowRight,
  ShieldAlert
} from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { notificationService } from '../../services/notification.service';
import { NotificationItem, NotificationType } from '../../types/notification.types';
import { PaginationMeta } from '../../types/api.types';
import { Button } from '../../components/common/Button';
import { Pagination } from '../../components/common/Pagination';
import { formatDate } from '../../utils/formatters';
import { toast } from 'sonner';

export const NotificationsPage: React.FC = () => {
  const navigate = useNavigate();

  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const [meta, setMeta] = useState<PaginationMeta>({
    page: 1,
    per_page: 15,
    total: 0,
    total_pages: 1,
    has_next: false,
    has_prev: false
  });
  const [page, setPage] = useState(1);
  const [perPage] = useState(15);
  const [statusFilter, setStatusFilter] = useState<string>('');
  const [loading, setLoading] = useState(true);
  const [triggeringSweep, setTriggeringSweep] = useState(false);

  const fetchNotifications = async () => {
    try {
      setLoading(true);
      const res = await notificationService.getNotifications(
        undefined,
        statusFilter || undefined,
        page,
        perPage
      );
      setNotifications(res.data);
      if (res.pagination) {
        setMeta(res.pagination);
      }
    } catch (err: any) {
      toast.error(err.message || 'Failed to fetch notifications.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchNotifications();
  }, [page, statusFilter]);

  const handleMarkAsRead = async (notifId: number) => {
    try {
      await notificationService.markAsRead(notifId);
      toast.success('Notification marked as read.');
      setNotifications((prev) =>
        prev.map((n) => (n.id === notifId ? { ...n, status: 'READ', read_at: new Date().toISOString() } : n))
      );
    } catch (err: any) {
      toast.error(err.message || 'Failed to update notification.');
    }
  };

  const handleTriggerSweep = async () => {
    try {
      setTriggeringSweep(true);
      const res = await notificationService.triggerReminderSweep();
      toast.success(
        `Automated reminder sweep completed: ${res.total_generated} alerts dispatched.`
      );
      fetchNotifications();
    } catch (err: any) {
      toast.error(err.message || 'Failed to run reminder sweep.');
    } finally {
      setTriggeringSweep(false);
    }
  };

  const getNotifIcon = (type: NotificationType) => {
    switch (type) {
      case 'MISSING_DOCUMENT':
        return (
          <div className="w-10 h-10 rounded-full bg-red-50 text-red-600 flex items-center justify-center shrink-0">
            <FileX className="w-5 h-5" />
          </div>
        );
      case 'EXPIRED_DOCUMENT':
        return (
          <div className="w-10 h-10 rounded-full bg-red-50 text-red-600 flex items-center justify-center shrink-0">
            <ShieldAlert className="w-5 h-5" />
          </div>
        );
      case 'EXPIRING_DOCUMENT':
        return (
          <div className="w-10 h-10 rounded-full bg-amber-50 text-amber-600 flex items-center justify-center shrink-0">
            <Clock className="w-5 h-5" />
          </div>
        );
      case 'REJECTED_DOCUMENT':
        return (
          <div className="w-10 h-10 rounded-full bg-rose-50 text-rose-600 flex items-center justify-center shrink-0">
            <AlertTriangle className="w-5 h-5" />
          </div>
        );
      case 'PENDING_VERIFICATION':
        return (
          <div className="w-10 h-10 rounded-full bg-blue-50 text-samsung-blue flex items-center justify-center shrink-0">
            <FileCheck className="w-5 h-5" />
          </div>
        );
      default:
        return (
          <div className="w-10 h-10 rounded-full bg-gray-100 text-gray-600 flex items-center justify-center shrink-0">
            <Bell className="w-5 h-5" />
          </div>
        );
    }
  };

  return (
    <div className="space-y-8 max-w-5xl mx-auto">
      {/* Top Banner */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <span className="text-xs font-bold tracking-widest uppercase text-samsung-blue">
            Alerts & Automated Communications
          </span>
          <h1 className="text-3xl font-extrabold text-samsung-black tracking-tight mt-1">
            Notification Center
          </h1>
          <p className="text-sm text-samsung-grey mt-1">
            Automated compliance reminders, document status updates, and audit alerts.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <Button
            variant="primary"
            onClick={handleTriggerSweep}
            isLoading={triggeringSweep}
            className="rounded-full shadow-md"
          >
            <RotateCw className="w-4 h-4 mr-2" />
            Trigger Reminder Sweep
          </Button>
        </div>
      </div>

      {/* Filter Tabs */}
      <div className="bg-white p-3 rounded-3xl border border-gray-100 shadow-sm flex items-center justify-between">
        <div className="flex bg-samsung-surface p-1 rounded-full border border-gray-200">
          <button
            onClick={() => {
              setStatusFilter('');
              setPage(1);
            }}
            className={`px-4 py-1.5 text-xs font-semibold rounded-full transition-all ${
              statusFilter === ''
                ? 'bg-samsung-black text-white shadow-sm'
                : 'text-samsung-grey hover:text-samsung-black'
            }`}
          >
            All Alerts ({meta.total})
          </button>
          <button
            onClick={() => {
              setStatusFilter('UNREAD');
              setPage(1);
            }}
            className={`px-4 py-1.5 text-xs font-semibold rounded-full transition-all ${
              statusFilter === 'UNREAD'
                ? 'bg-samsung-black text-white shadow-sm'
                : 'text-samsung-grey hover:text-samsung-black'
            }`}
          >
            Unread Only
          </button>
          <button
            onClick={() => {
              setStatusFilter('READ');
              setPage(1);
            }}
            className={`px-4 py-1.5 text-xs font-semibold rounded-full transition-all ${
              statusFilter === 'READ'
                ? 'bg-samsung-black text-white shadow-sm'
                : 'text-samsung-grey hover:text-samsung-black'
            }`}
          >
            Archived / Read
          </button>
        </div>
      </div>

      {/* Notifications List */}
      {loading ? (
        <div className="space-y-4">
          {[1, 2, 3, 4].map((i) => (
            <div
              key={i}
              className="bg-white p-6 rounded-3xl border border-gray-100 animate-pulse flex items-start gap-4"
            >
              <div className="w-10 h-10 rounded-full bg-gray-200 shrink-0" />
              <div className="space-y-2 flex-1">
                <div className="h-4 bg-gray-200 rounded w-1/3" />
                <div className="h-3 bg-gray-100 rounded w-2/3" />
                <div className="h-3 bg-gray-100 rounded w-1/4" />
              </div>
            </div>
          ))}
        </div>
      ) : notifications.length === 0 ? (
        <div className="bg-white rounded-3xl p-12 text-center border border-gray-100 shadow-sm">
          <div className="w-16 h-16 rounded-full bg-gray-50 flex items-center justify-center mx-auto mb-4 text-samsung-grey">
            <CheckCircle className="w-8 h-8" />
          </div>
          <h3 className="font-extrabold text-lg text-samsung-black">No notifications found</h3>
          <p className="text-sm text-samsung-grey max-w-sm mx-auto mt-1">
            {statusFilter === 'UNREAD'
              ? 'You have caught up with all automated alerts.'
              : 'There are currently no compliance alerts or reminders registered.'}
          </p>
        </div>
      ) : (
        <div className="space-y-3">
          {notifications.map((notif) => {
            const isUnread = notif.status === 'UNREAD';
            return (
              <div
                key={notif.id}
                className={`p-6 rounded-3xl border transition-all ${
                  isUnread
                    ? 'bg-white border-blue-100 shadow-sm hover:shadow-md'
                    : 'bg-white/80 border-gray-100 opacity-90'
                }`}
              >
                <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
                  <div className="flex items-start gap-4">
                    {getNotifIcon(notif.notification_type)}

                    <div className="space-y-1">
                      <div className="flex items-center gap-2 flex-wrap">
                        <span className="font-bold text-sm text-samsung-black">
                          {notif.title}
                        </span>
                        {isUnread && (
                          <span className="w-2 h-2 rounded-full bg-samsung-blue" />
                        )}
                        <span className="text-[10px] font-mono font-semibold px-2 py-0.5 rounded-full bg-samsung-surface text-samsung-grey border border-gray-200">
                          {notif.notification_type}
                        </span>
                      </div>

                      <p className="text-xs text-samsung-black font-medium leading-relaxed">
                        {notif.message}
                      </p>

                      {notif.action_required && (
                        <div className="pt-1 flex items-center gap-1.5 text-xs text-samsung-blue font-semibold">
                          <span>Action:</span>
                          <span className="text-samsung-black font-normal">
                            {notif.action_required}
                          </span>
                        </div>
                      )}

                      <div className="flex items-center gap-3 text-[11px] text-samsung-grey pt-1">
                        <span>{formatDate(notif.created_at)}</span>
                        <span>•</span>
                        <button
                          onClick={() => navigate(`/employees/${notif.employee_id}`)}
                          className="hover:text-samsung-blue font-mono font-bold flex items-center gap-1"
                        >
                          Emp: {notif.employee_id}
                          <ArrowRight className="w-3 h-3" />
                        </button>
                      </div>
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="flex items-center gap-2 self-end sm:self-auto shrink-0">
                    {isUnread && (
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => handleMarkAsRead(notif.id)}
                        className="text-xs h-8 px-3 rounded-full hover:bg-samsung-surface"
                      >
                        <Check className="w-3.5 h-3.5 mr-1" />
                        Mark Read
                      </Button>
                    )}
                    <Button
                      variant="primary"
                      size="sm"
                      onClick={() => navigate(`/employees/${notif.employee_id}`)}
                      className="text-xs h-8 px-3 rounded-full"
                    >
                      View Dossier
                    </Button>
                  </div>
                </div>
              </div>
            );
          })}

          <div className="pt-4 flex justify-center">
            <Pagination
              meta={meta}
              onPageChange={(p) => setPage(p)}
            />
          </div>
        </div>
      )}
    </div>
  );
};
