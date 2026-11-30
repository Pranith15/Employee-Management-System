import React, { useState, useEffect } from 'react';
import { Users, Building2, Calendar, FileText, Loader2 } from 'lucide-react';
import { api } from '../../services/api';

export default function AdminDashboard() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const data = await api.getAdminDashboardStats();
        setStats(data);
      } catch (err) {
        console.error("Failed to load admin stats:", err);
      } finally {
        setLoading(false);
      }
    };
    fetchStats();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <Loader2 className="w-8 h-8 animate-spin text-indigo-600" />
      </div>
    );
  }

  const statCards = [
    {
      title: 'Total Employees',
      value: stats?.total_employees ?? 2,
      icon: Users,
    },
    {
      title: 'Departments',
      value: stats?.departments_count ?? 10,
      icon: Building2,
    },
    {
      title: "Today's Attendance",
      value: stats?.today_attendance ?? 0,
      icon: Calendar,
    },
    {
      title: 'Pending Leaves',
      value: stats?.pending_leaves ?? 0,
      icon: FileText,
    },
  ];

  return (
    <div className="space-y-8">
      {/* Page Header */}
      <div>
        <h1 className="text-2xl md:text-3xl font-bold text-slate-900 tracking-tight">
          Dashboard
        </h1>
        <p className="text-slate-500 text-sm mt-1">
          Welcome back, Admin — here's your overview
        </p>
      </div>

      {/* 4 Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        {statCards.map((card, idx) => {
          const Icon = card.icon;
          return (
            <div
              key={idx}
              className="bg-white p-6 rounded-xl border border-slate-200/80 shadow-sm flex items-center justify-between"
            >
              <div>
                <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">
                  {card.title}
                </p>
                <h3 className="text-3xl font-bold text-slate-900">
                  {card.value}
                </h3>
              </div>
              <div className="w-12 h-12 rounded-xl bg-slate-50 border border-slate-100 flex items-center justify-center text-slate-500">
                <Icon size={22} />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
