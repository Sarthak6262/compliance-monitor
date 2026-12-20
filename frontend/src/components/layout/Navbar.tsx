import React, { useState, useEffect } from 'react';
import { Menu, Bell, LogOut, Shield, User as UserIcon, Code2, ExternalLink } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { notificationService } from '../../services/notification.service';
import { Link, useLocation } from 'react-router-dom';

export interface NavbarProps {
  onMobileMenuOpen: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({ onMobileMenuOpen }) => {
  const { user, logout } = useAuth();
  const location = useLocation();
  const [unreadCount, setUnreadCount] = useState<number>(0);
  const [profileDropdownOpen, setProfileDropdownOpen] = useState(false);

  useEffect(() => {
    const fetchUnread = async () => {
      try {
        const res = await notificationService.getNotifications(undefined, 'UNREAD', 1, 1);
        setUnreadCount(res.pagination.total);
      } catch {
        // silent fallback
      }
    };
    fetchUnread();
    const interval = setInterval(fetchUnread, 30000);
    return () => clearInterval(interval);
  }, []);

  const getPageTitle = () => {
    const path = location.pathname;
    if (path.startsWith('/dashboard')) return 'Dashboard Overview';
    if (path.startsWith('/employees/')) return 'Employee Profile';
    if (path === '/employees') return 'Employee Directory';
    if (path === '/documents/master' || path === '/documents/types') return 'Document Types Registry';
    if (path === '/documents') return 'Document Management';
    if (path === '/verification') return 'Document Verification Queue';
    if (path === '/compliance') return 'Compliance Monitoring';
    if (path === '/expiry') return 'Document Expiry Center';
    if (path === '/notifications') return 'Notification Alerts';
    if (path === '/reports') return 'Executive Reports & Analytics';
    if (path === '/settings') return 'System Settings';
    return 'HR Compliance Portal';
  };

  return (
    <header className="sticky top-0 z-30 h-20 bg-white/80 backdrop-blur-md border-b border-neutral-100 flex items-center justify-between px-6 sm:px-8">
      {/* Left: Mobile trigger & Page Title */}
      <div className="flex items-center gap-4">
        <button
          onClick={onMobileMenuOpen}
          className="lg:hidden w-10 h-10 rounded-full bg-neutral-100 text-neutral-700 flex items-center justify-center hover:bg-neutral-200"
        >
          <Menu className="w-5 h-5" />
        </button>
        <div>
          <h1 className="text-xl sm:text-2xl font-extrabold text-black tracking-tight">
            {getPageTitle()}
          </h1>
        </div>
      </div>

      {/* Right: Quick actions & Profile */}
      <div className="flex items-center gap-3">
        {/* GitHub Project Link */}
        <a
          href="https://github.com/Sarthak6262/compliance-monitor"
          target="_blank"
          rel="noopener noreferrer"
          title="View Compliance Monitor on GitHub"
          className="hidden sm:inline-flex items-center gap-1.5 px-3.5 py-2 rounded-full bg-neutral-100 hover:bg-neutral-200 text-black text-xs font-bold transition-colors"
        >
          <Code2 className="w-3.5 h-3.5 text-samsung-blue" />
          <span>GitHub Repo</span>
          <ExternalLink className="w-3 h-3 text-neutral-400" />
        </a>

        {/* Notification Bell */}
        <Link
          to="/notifications"
          className="relative w-10 h-10 rounded-full bg-neutral-100 text-neutral-700 hover:bg-neutral-200 flex items-center justify-center transition-colors"
        >
          <Bell className="w-4 h-4" />
          {unreadCount > 0 && (
            <span className="absolute -top-1 -right-1 w-5 h-5 rounded-full bg-samsung-blue text-white text-[10px] font-extrabold flex items-center justify-center border-2 border-white shadow-sm">
              {unreadCount > 9 ? '9+' : unreadCount}
            </span>
          )}
        </Link>

        {/* User Profile Dropdown */}
        <div className="relative">
          <button
            onClick={() => setProfileDropdownOpen(!profileDropdownOpen)}
            className="flex items-center gap-3 py-1.5 px-3 rounded-full bg-samsung-surface hover:bg-neutral-200/80 transition-all border border-neutral-200/50"
          >
            <div className="w-7 h-7 rounded-full bg-black text-white text-xs font-bold flex items-center justify-center">
              {user?.username?.charAt(0).toUpperCase()}
            </div>
            <div className="hidden sm:block text-left pr-1">
              <span className="block text-xs font-bold text-black leading-tight">
                {user?.username}
              </span>
              <span className="block text-[10px] text-neutral-500 font-semibold uppercase">
                {user?.role}
              </span>
            </div>
          </button>

          {profileDropdownOpen && (
            <>
              <div
                className="fixed inset-0 z-40"
                onClick={() => setProfileDropdownOpen(false)}
              />
              <div className="absolute right-0 mt-2 w-56 bg-white rounded-2xl shadow-samsung-lg border border-neutral-100 py-2 z-50 animate-in fade-in zoom-in-95">
                <div className="px-4 py-3 border-b border-neutral-100">
                  <p className="text-xs font-bold text-black">{user?.username}</p>
                  <p className="text-xs text-neutral-500 truncate">{user?.email}</p>
                  <span className="mt-1.5 inline-block px-2 py-0.5 rounded-full bg-neutral-100 text-[10px] font-bold text-neutral-700">
                    Role: {user?.role}
                  </span>
                </div>

                <div className="py-1">
                  <Link
                    to="/settings"
                    onClick={() => setProfileDropdownOpen(false)}
                    className="flex items-center gap-2.5 px-4 py-2 text-xs font-semibold text-neutral-700 hover:bg-neutral-50"
                  >
                    <UserIcon className="w-4 h-4 text-neutral-400" />
                    Account Settings
                  </Link>
                </div>

                <div className="pt-1 border-t border-neutral-100">
                  <button
                    onClick={() => {
                      setProfileDropdownOpen(false);
                      logout();
                    }}
                    className="w-full flex items-center gap-2.5 px-4 py-2 text-xs font-semibold text-rose-600 hover:bg-rose-50 text-left transition-colors"
                  >
                    <LogOut className="w-4 h-4" />
                    Sign Out
                  </button>
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </header>
  );
};
