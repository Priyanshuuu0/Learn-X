import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Brain, Lock, Mail, User, Sparkles, GraduationCap, ArrowRight } from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';

export const Login = () => {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const demoAccounts = [
    { name: 'Rahul Sharma', email: 'rahul@demo.com', role: 'Student (Weak in Fractions/Ratio)', target: '/student/dashboard' },
    { name: 'Priya Patel', email: 'priya@demo.com', role: 'Student (High Performer - 85%)', target: '/student/dashboard' },
    { name: 'Aman Verma', email: 'aman@demo.com', role: 'Student (Struggles with Percentage)', target: '/student/dashboard' },
    { name: 'Sneha Gupta', email: 'sneha@demo.com', role: 'Student (Weak in Ratio)', target: '/student/dashboard' },
    { name: 'Dr. Ramesh Sharma', email: 'teacher@demo.com', role: 'Teacher Portal', target: '/teacher/dashboard' },
  ];

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const user = await login(email, password);
      if (user.role === 'teacher') {
        navigate('/teacher/dashboard');
      } else {
        navigate('/student/dashboard');
      }
    } catch (err) {
      setError(err.message || 'Login failed. Please check your credentials.');
    } finally {
      setLoading(false);
    }
  };

  const handleQuickLogin = async (demoEmail, target) => {
    setEmail(demoEmail);
    setPassword('demo123');
    setLoading(true);
    setError('');

    try {
      await login(demoEmail, 'demo123');
      navigate(target);
    } catch (err) {
      setError('Failed to log in with demo account.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto py-8 space-y-8">
      <div className="text-center space-y-2">
        <div className="w-12 h-12 rounded-2xl bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400 mx-auto">
          <Brain className="w-6 h-6" />
        </div>
        <h1 className="text-3xl font-extrabold text-white font-outfit">Welcome to LEARN-X</h1>
        <p className="text-slate-400 text-sm">Sign in to access your student hub or teacher dashboard</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8 items-start">
        {/* Form Login */}
        <Card title="Sign In" subtitle="Enter your registered email and password">
          {error && (
            <div className="mb-4 p-3 rounded-xl bg-rose-500/10 border border-rose-500/20 text-rose-400 text-xs font-medium">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1.5">Email Address</label>
              <div className="relative">
                <Mail className="w-4 h-4 text-slate-500 absolute left-3 top-3" />
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="student@demo.com"
                  className="w-full bg-slate-900 border border-slate-800 rounded-xl pl-9 pr-4 py-2 text-sm text-white focus:outline-none focus:border-indigo-500"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1.5">Password</label>
              <div className="relative">
                <Lock className="w-4 h-4 text-slate-500 absolute left-3 top-3" />
                <input
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full bg-slate-900 border border-slate-800 rounded-xl pl-9 pr-4 py-2 text-sm text-white focus:outline-none focus:border-indigo-500"
                />
              </div>
            </div>

            <Button type="submit" variant="gradient" className="w-full" disabled={loading}>
              {loading ? 'Authenticating...' : 'Sign In'}
            </Button>
          </form>
        </Card>

        {/* SIH One-Click Quick Demo Sign In */}
        <Card
          title="One-Click Demo Accounts"
          subtitle="Select a pre-configured demo persona for fast testing"
          className="border-indigo-500/30"
        >
          <div className="space-y-3">
            {demoAccounts.map((acc, i) => (
              <button
                key={i}
                type="button"
                onClick={() => handleQuickLogin(acc.email, acc.target)}
                className="w-full p-3 rounded-xl bg-slate-900/80 border border-slate-800 hover:border-indigo-500/50 hover:bg-indigo-950/20 text-left transition-all group flex items-center justify-between"
              >
                <div>
                  <div className="text-xs font-bold text-slate-200 group-hover:text-indigo-300 flex items-center gap-1.5">
                    <span>{acc.name}</span>
                    {acc.email.includes('teacher') && (
                      <span className="px-1.5 py-0.5 rounded bg-purple-500/20 text-purple-300 text-[10px]">Teacher</span>
                    )}
                  </div>
                  <div className="text-[11px] text-slate-400 mt-0.5">{acc.role}</div>
                </div>
                <ArrowRight className="w-4 h-4 text-slate-600 group-hover:text-indigo-400 group-hover:translate-x-0.5 transition-all" />
              </button>
            ))}
          </div>
        </Card>
      </div>
    </div>
  );
};
