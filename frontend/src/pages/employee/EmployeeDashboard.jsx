import React, { useState, useEffect } from 'react';
import { Calendar, FileText, DollarSign, ArrowRight, Loader2 } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { api } from '../../services/api';
import { useAuth } from '../../context/AuthContext';

export default function EmployeeDashboard() {
  const { user } = useAuth();
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const data = await api.getEmployeeDashboardStats();
        setStats(data);
      } catch (err) {
        console.error("Failed to load employee stats:", err);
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

  const firstName = stats?.profile?.first_name || user?.first_name || 'Employee';
  const position = stats?.profile?.position || user?.position || 'Staff';
  const department = stats?.profile?.department || user?.department || 'Operations';
  const latestPayslipFormatted = stats?.latest_payslip ? `$${Number(stats.latest_payslip).toLocaleString()}` : '$0';

  const statCards = [
    {
      title: 'Days Present',
      value: stats?.days_present ?? 1,
      icon: Calendar,
    },
    {
      title: 'Pending Leaves',
      value: stats?.pending_leaves ?? 0,
      icon: FileText,
    },
    {
      title: 'Latest Payslip',
      value: latestPayslipFormatted,
      icon: DollarSign,
    },
  ];

  return (
    <div className="space-y-8">
      {/* Personalized Header matching video */}
      <div>
        <h1 className="text-2xl md:text-3xl font-bold text-slate-900 tracking-tight">
          Welcome, {firstName}!
        </h1>
        <p className="text-slate-500 text-sm mt-1">
          {position} - {department}
        </p>
      </div>

      {/* 3 Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-6">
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

      {/* Quick Action Buttons matching video */}
      <div className="flex flex-wrap items-center gap-4 pt-2">
        <button
          onClick={() => navigate('/attendance')}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-[#4f46e5] hover:bg-[#4338ca] text-white text-sm font-medium shadow-sm transition-all cursor-pointer"
        >
          <span>Mark Attendance</span>
          <ArrowRight size={16} />
        </button>

        <button
          onClick={() => navigate('/leave')}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-white border border-slate-200 hover:border-slate-300 text-slate-700 text-sm font-medium shadow-xs transition-all cursor-pointer"
        >
          <span>Apply for Leave</span>
        </button>
      </div>
    </div>
  );
}
