import React from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { LayoutDashboard, Calendar, FileText, DollarSign, Settings, LogOut, ChevronRight, User } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function EmployeeLayout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const navItems = [
    { name: 'Dashboard', path: '/dashboard', icon: LayoutDashboard },
    { name: 'Attendance', path: '/attendance', icon: Calendar },
    { name: 'Leave', path: '/leave', icon: FileText },
    { name: 'Payslips', path: '/payslips', icon: DollarSign },
    { name: 'Settings', path: '/settings', icon: Settings },
  ];

  const fullName = user?.full_name || `${user?.first_name || 'Employee'} ${user?.last_name || ''}`.trim();
  const initial = (user?.first_name || 'E').charAt(0).toUpperCase();

  return (
    <div className="flex min-h-screen bg-[#f8fafc]">
      {/* Sidebar */}
      <aside className="w-64 bg-[#0d1322] text-slate-300 flex flex-col justify-between shrink-0 select-none border-r border-slate-900">
        <div>
          {/* Brand Header */}
          <div className="px-6 pt-6 pb-5 flex items-center gap-3">
            <div className="w-9 h-9 rounded-full bg-slate-800/80 flex items-center justify-center text-slate-200">
              <User size={20} />
            </div>
            <div>
              <div className="font-semibold text-white tracking-tight leading-snug">Employee MS</div>
              <div className="text-[11px] text-slate-400 font-normal">Management System</div>
            </div>
          </div>

          {/* User Profile Card */}
          <div className="mx-4 mb-6 p-3 rounded-xl bg-[#151d30] border border-slate-800/80 flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-indigo-950/70 text-indigo-400 border border-indigo-900/40 flex items-center justify-center font-semibold text-sm">
              {initial}
            </div>
            <div className="overflow-hidden">
              <div className="font-medium text-white text-sm truncate">{fullName}</div>
              <div className="text-xs text-slate-400 truncate">Employee</div>
            </div>
          </div>

          {/* Navigation Section */}
          <div className="px-5 mb-2">
            <div className="text-[10px] font-bold text-slate-400 tracking-wider uppercase">
              Navigation
            </div>
          </div>

          <nav className="px-3 space-y-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.path}
                  to={item.path}
                  end={item.path === '/dashboard'}
                  className={({ isActive }) =>
                    `flex items-center justify-between px-3.5 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                      isActive
                        ? 'bg-[#1a233a] text-white border-l-2 border-indigo-500'
                        : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/50'
                    }`
                  }
                >
                  {({ isActive }) => (
                    <>
                      <div className="flex items-center gap-3">
                        <Icon size={18} className={isActive ? 'text-indigo-400' : 'text-slate-400'} />
                        <span>{item.name}</span>
                      </div>
                      {isActive && <ChevronRight size={14} className="text-indigo-400" />}
                    </>
                  )}
                </NavLink>
              );
            })}
          </nav>
        </div>

        {/* Logout Bottom Anchor */}
        <div className="p-4 border-t border-slate-900">
          <button
            onClick={handleLogout}
            className="w-full flex items-center gap-3 px-3.5 py-2.5 rounded-lg text-sm font-medium text-slate-400 hover:text-red-400 hover:bg-slate-900/60 transition-colors"
          >
            <LogOut size={18} />
            <span>Log out</span>
          </button>
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="flex-1 overflow-y-auto px-8 py-8 md:px-12 md:py-10 relative">
        <Outlet />
      </main>
    </div>
  );
}
