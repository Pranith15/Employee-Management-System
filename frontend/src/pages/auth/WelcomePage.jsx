import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';

export default function WelcomePage() {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen flex flex-col md:flex-row">
      {/* Left Hero Panel */}
      <div className="md:w-1/2 bg-[#12182c] text-white flex flex-col justify-center px-10 py-16 md:px-20 lg:px-28">
        <h1 className="text-4xl md:text-5xl font-bold tracking-tight mb-6 leading-tight">
          Employee<br />Management System
        </h1>
        <p className="text-slate-300 text-base md:text-lg leading-relaxed max-w-lg">
          Streamline your workforce operations, track attendance, manage payroll, and empower your team securely.
        </p>
      </div>

      {/* Right Portal Selection Panel */}
      <div className="md:w-1/2 bg-white flex flex-col justify-between px-10 py-12 md:px-20 lg:px-28">
        <div className="my-auto max-w-md w-full mx-auto">
          <h2 className="text-2xl md:text-3xl font-bold text-slate-900 mb-2">
            Welcome Back
          </h2>
          <p className="text-slate-500 text-sm mb-8">
            Select your portal to securely access the system.
          </p>

          <div className="space-y-4">
            {/* Admin Portal Card */}
            <button
              onClick={() => navigate('/login/admin')}
              className="w-full flex items-center justify-between p-5 rounded-xl border border-slate-200/90 hover:border-indigo-400 hover:shadow-md transition-all text-left group bg-white"
            >
              <span className="font-semibold text-slate-800 text-base group-hover:text-indigo-600 transition-colors">
                Admin Portal
              </span>
              <ArrowRight size={18} className="text-slate-400 group-hover:text-indigo-600 group-hover:translate-x-1 transition-all" />
            </button>

            {/* Employee Portal Card */}
            <button
              onClick={() => navigate('/login/employee')}
              className="w-full flex items-center justify-between p-5 rounded-xl border border-slate-200/90 hover:border-indigo-400 hover:shadow-md transition-all text-left group bg-white"
            >
              <span className="font-semibold text-slate-800 text-base group-hover:text-indigo-600 transition-colors">
                Employee Portal
              </span>
              <ArrowRight size={18} className="text-slate-400 group-hover:text-indigo-600 group-hover:translate-x-1 transition-all" />
            </button>
          </div>
        </div>

        {/* Footer */}
        <div className="text-center text-xs text-slate-400 pt-8">
          © 2026 GreatStack. All rights reserved.
        </div>
      </div>
    </div>
  );
}
