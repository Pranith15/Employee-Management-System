import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Eye, EyeOff, ArrowLeft, Loader2 } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';

export default function EmployeeLoginPage() {
  const [email, setEmail] = useState('john@example.com');
  const [password, setPassword] = useState('employee123');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      await login(email, password, 'EMPLOYEE');
      navigate('/dashboard');
    } catch (err) {
      setError(err.message || 'Invalid employee email or password.');
    } finally {
      setLoading(false);
    }
  };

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

      {/* Right Login Form Panel */}
      <div className="md:w-1/2 bg-white flex flex-col justify-between px-10 py-12 md:px-20 lg:px-28">
        <div className="my-auto max-w-md w-full mx-auto">
          {/* Back link */}
          <Link
            to="/login"
            className="inline-flex items-center gap-2 text-xs font-medium text-slate-500 hover:text-slate-800 mb-8 transition-colors"
          >
            <ArrowLeft size={14} />
            <span>Back to portals</span>
          </Link>

          <h2 className="text-2xl md:text-3xl font-bold text-slate-900 mb-2">
            Employee Portal
          </h2>
          <p className="text-slate-500 text-sm mb-6">
            Sign in to access your account
          </p>

          {error && (
            <div className="mb-5 p-3 rounded-lg bg-red-50 border border-red-200 text-red-600 text-sm">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                Email address
              </label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="john@example.com"
                className="w-full px-3.5 py-2.5 rounded-lg border border-slate-200 text-slate-800 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500 transition-all bg-slate-50/50"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                Password
              </label>
              <div className="relative">
                <input
                  type={showPassword ? 'text' : 'password'}
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full px-3.5 py-2.5 rounded-lg border border-slate-200 text-slate-800 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500 transition-all bg-slate-50/50 pr-10"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600"
                >
                  {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </div>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full mt-2 py-3 px-4 rounded-lg bg-[#4f46e5] hover:bg-[#4338ca] text-white font-medium text-sm shadow-sm transition-all flex items-center justify-center gap-2 disabled:opacity-70 cursor-pointer"
            >
              {loading ? <Loader2 size={18} className="animate-spin" /> : 'Sign in'}
            </button>
          </form>
        </div>

        <div className="text-center text-xs text-slate-400 pt-8">
          © 2026 GreatStack. All rights reserved.
        </div>
      </div>
    </div>
  );
}
