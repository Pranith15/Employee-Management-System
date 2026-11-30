import React, { useState, useEffect } from 'react';
import { Calendar, AlertCircle, Clock, LogIn, LogOut, Loader2 } from 'lucide-react';
import { api } from '../../services/api';

export default function EmployeeAttendance() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(false);
  const [msg, setMsg] = useState('');

  const fetchAttendance = async () => {
    try {
      setLoading(true);
      const res = await api.getMyAttendance();
      setData(res);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAttendance();
  }, []);

  const handleClockIn = async () => {
    try {
      setActionLoading(true);
      setMsg('');
      const res = await api.clockIn();
      setMsg(res.message);
      fetchAttendance();
    } catch (err) {
      alert(err.message || 'Clock-in failed.');
    } finally {
      setActionLoading(false);
    }
  };

  const handleClockOut = async () => {
    try {
      setActionLoading(true);
      setMsg('');
      const res = await api.clockOut();
      setMsg(res.message);
      fetchAttendance();
    } catch (err) {
      alert(err.message || 'Clock-out failed.');
    } finally {
      setActionLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <Loader2 className="w-8 h-8 animate-spin text-indigo-600" />
      </div>
    );
  }

  const metrics = data?.metrics || {};
  const history = data?.recent_activity || [];

  const statCards = [
    {
      title: 'Days Present',
      value: metrics.days_present ?? 1,
      icon: Calendar,
    },
    {
      title: 'Late Arrivals',
      value: metrics.late_arrivals ?? 1,
      icon: AlertCircle,
    },
    {
      title: 'Avg. Work Hrs',
      value: metrics.avg_work_hours ?? '8.5 Hrs',
      icon: Clock,
    },
  ];

  const isClockedIn = metrics.is_clocked_in;
  const isClockedOut = metrics.is_clocked_out;

  return (
    <div className="space-y-8 pb-20">
      {/* Header */}
      <div>
        <h1 className="text-2xl md:text-3xl font-bold text-slate-900 tracking-tight">
          Attendance
        </h1>
        <p className="text-slate-500 text-sm mt-1">
          Track your work hours and daily check-ins
        </p>
      </div>

      {msg && (
        <div className="p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-600 text-xs">
          {msg}
        </div>
      )}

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

      {/* Recent Activity Table Container */}
      <div className="space-y-3">
        <h3 className="text-sm font-bold text-slate-900">Recent Activity</h3>
        <div className="bg-white rounded-xl border border-slate-200/90 shadow-sm overflow-hidden">
          {history.length === 0 ? (
            <div className="text-center py-16 text-slate-500 text-sm">
              No recent attendance logs.
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse text-sm">
                <thead>
                  <tr className="border-b border-slate-100 bg-slate-50/60 text-[11px] font-bold text-slate-400 uppercase tracking-wider">
                    <th className="py-4 px-6">Date</th>
                    <th className="py-4 px-6">Check In</th>
                    <th className="py-4 px-6">Check Out</th>
                    <th className="py-4 px-6">Working Hours</th>
                    <th className="py-4 px-6">Day Type</th>
                    <th className="py-4 px-6">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {history.map((row) => {
                    const isLate = row.status === 'LATE';
                    return (
                      <tr key={row.id} className="hover:bg-slate-50/50 transition-colors">
                        <td className="py-4 px-6 font-semibold text-slate-900">
                          {row.formatted_date}
                        </td>
                        <td className="py-4 px-6 text-slate-600">
                          {row.formatted_check_in}
                        </td>
                        <td className="py-4 px-6 text-slate-600">
                          {row.formatted_check_out}
                        </td>
                        <td className="py-4 px-6 text-slate-700 font-medium">
                          {row.display_working_hours}
                        </td>
                        <td className="py-4 px-6">
                          <span className="px-2.5 py-1 rounded-md text-xs font-medium bg-indigo-50 text-indigo-700">
                            {row.day_type === 'IN_PROGRESS' ? 'In Progress' : row.day_type}
                          </span>
                        </td>
                        <td className="py-4 px-6">
                          {isLate ? (
                            <span className="px-2.5 py-1 rounded-md text-xs font-semibold bg-amber-50 text-amber-600">
                              LATE
                            </span>
                          ) : (
                            <span className="px-2.5 py-1 rounded-md text-xs font-semibold bg-emerald-50 text-emerald-600">
                              ON TIME
                            </span>
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      {/* Floating Bottom-Right Action Button matching video */}
      <div className="fixed bottom-8 right-8 z-40">
        {!isClockedIn ? (
          <button
            onClick={handleClockIn}
            disabled={actionLoading}
            className="flex items-center gap-3 px-6 py-3.5 rounded-2xl bg-[#4f46e5] hover:bg-[#4338ca] text-white shadow-xl transition-all cursor-pointer group hover:scale-[1.02]"
          >
            <LogIn size={20} className="group-hover:translate-x-0.5 transition-transform" />
            <div className="text-left">
              <div className="font-bold text-sm leading-tight">Clock In</div>
              <div className="text-[11px] text-indigo-200">Click to start your shift</div>
            </div>
          </button>
        ) : !isClockedOut ? (
          <button
            onClick={handleClockOut}
            disabled={actionLoading}
            className="flex items-center gap-3 px-6 py-3.5 rounded-2xl bg-[#0f172a] hover:bg-slate-800 text-white shadow-xl transition-all cursor-pointer group hover:scale-[1.02] border border-slate-700"
          >
            <LogOut size={20} className="text-slate-300 group-hover:translate-x-0.5 transition-transform" />
            <div className="text-left">
              <div className="font-bold text-sm leading-tight">Clock Out</div>
              <div className="text-[11px] text-slate-400">Click to end your shift</div>
            </div>
          </button>
        ) : (
          <div className="px-5 py-3 rounded-2xl bg-emerald-50 border border-emerald-200 text-emerald-700 text-xs font-medium shadow-md">
            Shift completed for today
          </div>
        )}
      </div>
    </div>
  );
}
