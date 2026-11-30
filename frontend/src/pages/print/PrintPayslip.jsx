import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Printer, ArrowLeft, Loader2 } from 'lucide-react';
import { api } from '../../services/api';

export default function PrintPayslip() {
  const { id } = useParams();
  const [payslip, setPayslip] = useState(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    const fetchSlip = async () => {
      try {
        setLoading(true);
        const data = await api.getPayslip(id);
        setPayslip(data);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchSlip();
  }, [id]);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-slate-100">
        <Loader2 className="w-8 h-8 animate-spin text-indigo-600" />
      </div>
    );
  }

  if (!payslip) {
    return (
      <div className="flex flex-col items-center justify-center min-h-screen bg-slate-100 p-4">
        <p className="text-slate-600 mb-4">Payslip not found.</p>
        <button
          onClick={() => navigate(-1)}
          className="px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm"
        >
          Go Back
        </button>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-100/70 py-10 px-4 flex flex-col items-center">
      {/* Action Bar (hidden in print) */}
      <div className="max-w-2xl w-full flex items-center justify-between mb-6 no-print">
        <button
          onClick={() => navigate(-1)}
          className="inline-flex items-center gap-2 px-3.5 py-2 rounded-lg bg-white border border-slate-200 text-xs font-medium text-slate-700 hover:bg-slate-50 transition-colors shadow-xs"
        >
          <ArrowLeft size={14} />
          <span>Back</span>
        </button>

        <button
          onClick={() => window.print()}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-[#4f46e5] hover:bg-[#4338ca] text-white text-xs font-medium shadow-sm transition-colors cursor-pointer"
        >
          <Printer size={14} />
          <span>Print / Save as PDF</span>
        </button>
      </div>

      {/* Printable Sheet matching Video Exactly */}
      <div className="max-w-2xl w-full bg-white rounded-xl shadow-lg border border-slate-200/80 p-10 sm:p-14 print:shadow-none print:border-none print:p-8">
        {/* Document Header */}
        <div className="text-center pb-6 border-b border-slate-200">
          <h1 className="text-2xl font-bold tracking-widest text-slate-900 uppercase">
            Payslip
          </h1>
          <p className="text-xs text-slate-500 font-medium mt-1">
            {payslip.period_display}
          </p>
        </div>

        {/* 2-Column Metadata Grid */}
        <div className="grid grid-cols-2 gap-6 py-6 border-b border-slate-200 text-xs">
          <div className="space-y-4">
            <div>
              <span className="block font-bold text-slate-400 uppercase tracking-wider text-[10px]">
                Employee Name
              </span>
              <span className="font-semibold text-slate-900 text-sm mt-0.5 block">
                {payslip.employee_name}
              </span>
            </div>
            <div>
              <span className="block font-bold text-slate-400 uppercase tracking-wider text-[10px]">
                Email
              </span>
              <span className="font-medium text-slate-700 mt-0.5 block">
                {payslip.employee_email}
              </span>
            </div>
          </div>

          <div className="space-y-4">
            <div>
              <span className="block font-bold text-slate-400 uppercase tracking-wider text-[10px]">
                Position
              </span>
              <span className="font-semibold text-slate-900 text-sm mt-0.5 block">
                {payslip.position}
              </span>
            </div>
            <div>
              <span className="block font-bold text-slate-400 uppercase tracking-wider text-[10px]">
                Period
              </span>
              <span className="font-medium text-slate-700 mt-0.5 block">
                {payslip.period_display}
              </span>
            </div>
          </div>
        </div>

        {/* Salary Breakdown Table */}
        <div className="py-6 border-b border-slate-200">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="text-slate-400 uppercase tracking-wider font-bold text-[10px]">
                <th className="pb-3 font-bold">Description</th>
                <th className="pb-3 text-right font-bold">Amount</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-slate-700">
              <tr>
                <td className="py-3 font-medium">Basic Salary</td>
                <td className="py-3 text-right font-medium">{payslip.basic_salary_formatted}</td>
              </tr>
              <tr>
                <td className="py-3 font-medium">Allowances</td>
                <td className="py-3 text-right font-medium text-emerald-600">{payslip.allowances_formatted}</td>
              </tr>
              <tr>
                <td className="py-3 font-medium">Deductions</td>
                <td className="py-3 text-right font-medium text-red-500">{payslip.deductions_formatted}</td>
              </tr>
            </tbody>
          </table>
        </div>

        {/* Total Net Salary */}
        <div className="pt-6 flex items-center justify-between">
          <span className="text-sm font-bold text-slate-900">
            Net Salary
          </span>
          <span className="text-lg font-bold text-slate-900">
            {payslip.net_salary_formatted}
          </span>
        </div>
      </div>
    </div>
  );
}
