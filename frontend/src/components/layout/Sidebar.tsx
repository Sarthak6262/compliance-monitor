import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  Users,
  FolderOpen,
  FileCheck2,
  ShieldAlert,
  CalendarClock,
  Bell,
  FileBarChart,
  Settings,
  ChevronLeft,
  ChevronRight,
  ShieldCheck,
  Award
} from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { cn } from '../../utils/cn';

export interface SidebarProps {
  collapsed: boolean;
  onToggle: () => void;
  mobileOpen: boolean;
  onMobileClose: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  collapsed,
  onToggle,
  mobileOpen,
  onMobileClose,
}) => {
  const { user, isHR, isAdmin } = useAuth();

  const navItems = [
    {
      label: 'Dashboard',
      path: '/dashboard',
      icon: LayoutDashboard,
      allowed: true,
    },
    {
      label: 'Employees',
      path: '/employees',
      icon: Users,
      allowed: true,
    },
    {
      label: 'Document Types',
      path: '/documents/master',
      icon: Award,
      allowed: isHR,
    },
    {
      label: 'Documents',
      path: '/documents',
      icon: FolderOpen,
      allowed: true,
    },
    {
      label: 'Verification',
      path: '/verification',
      icon: FileCheck2,
      allowed: isHR,
    },
    {
      label: 'Compliance',
      path: '/compliance',
      icon: ShieldAlert,
      allowed: true,
    },
    {
      label: 'Expiry Center',
      path: '/expiry',
      icon: CalendarClock,
      allowed: true,
    },
    {
      label: 'Notifications',
      path: '/notifications',
      icon: Bell,
      allowed: true,
    },
    {
      label: 'Reports',
      path: '/reports',
      icon: FileBarChart,
      allowed: isHR,
    },
    {
      label: 'Settings',
      path: '/settings',
      icon: Settings,
      allowed: true,
    },
  ];

  return (
    <>
      {/* Mobile Backdrop */}
      {mobileOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/40 backdrop-blur-sm lg:hidden"
          onClick={onMobileClose}
        />
      )}

      {/* Sidebar Container */}
      <aside
        className={cn(
          'fixed top-0 bottom-0 left-0 z-40 flex flex-col bg-white border-r border-neutral-100 transition-all duration-300 ease-in-out',
          collapsed ? 'w-20' : 'w-64',
          mobileOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
        )}
      >
        {/* Brand Header */}
        <div className="h-20 flex items-center justify-between px-6 border-b border-neutral-100/60">
          <div className="flex items-center gap-3 overflow-hidden">
            <div className="w-9 h-9 rounded-2xl bg-black text-white flex items-center justify-center font-extrabold text-lg flex-shrink-0 shadow-samsung-sm">
              <ShieldCheck className="w-5 h-5 text-samsung-blue" />
            </div>
            {!collapsed && (
              <div className="truncate">
                <span className="block text-sm font-extrabold tracking-tight text-black">
                  COMPLIANCE<span className="text-samsung-blue">.AI</span>
                </span>
                <span className="block text-[10px] uppercase font-bold text-neutral-400 tracking-wider">
                  Enterprise HR
                </span>
              </div>
            )}
          </div>

          <button
            onClick={onToggle}
            className="hidden lg:flex w-7 h-7 rounded-full bg-neutral-100 text-neutral-600 hover:bg-neutral-200 items-center justify-center transition-colors"
          >
            {collapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
          </button>
        </div>

        {/* Navigation Items */}
        <nav className="flex-1 overflow-y-auto px-3.5 py-5 space-y-1.5">
          {navItems
            .filter((item) => item.allowed)
            .map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.path}
                  to={item.path}
                  onClick={onMobileClose}
                  className={({ isActive }) =>
                    cn(
                      'flex items-center gap-3.5 px-3.5 py-3 rounded-2xl text-xs font-bold tracking-tight transition-all duration-150',
                      isActive
                        ? 'bg-black text-white shadow-samsung-sm'
                        : 'text-neutral-600 hover:bg-samsung-surface hover:text-black'
                    )
                  }
                >
                  <Icon className="w-5 h-5 flex-shrink-0" />
                  {!collapsed && <span className="truncate">{item.label}</span>}
                </NavLink>
              );
            })}
        </nav>

        {/* User Card in Footer */}
        <div className="p-3.5 border-t border-neutral-100/60">
          <div
            className={cn(
              'flex items-center gap-3 p-2.5 rounded-2xl bg-samsung-surface transition-all',
              collapsed && 'justify-center'
            )}
          >
            <div className="w-8 h-8 rounded-full bg-neutral-900 text-white font-bold text-xs flex items-center justify-center flex-shrink-0">
              {user?.username?.charAt(0).toUpperCase() || 'U'}
            </div>
            {!collapsed && (
              <div className="truncate text-left flex-1">
                <p className="text-xs font-bold text-black truncate">{user?.username}</p>
                <span className="inline-block px-1.5 py-0.5 rounded-md bg-white text-[10px] font-bold text-neutral-600 border border-neutral-200">
                  {user?.role}
                </span>
              </div>
            )}
          </div>
        </div>
      </aside>
    </>
  );
};
