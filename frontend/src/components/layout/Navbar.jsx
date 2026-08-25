import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { Brain, LogOut, User, Sparkles, GraduationCap } from 'lucide-react';
import { Button } from '../ui/Button';

export const Navbar = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <header className="sticky top-0 z-40 bg-slate-950/80 backdrop-blur-md border-b border-slate-800/80">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <Link to="/" className="flex items-center gap-3 group">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-indigo-600 to-purple-500 flex items-center justify-center shadow-lg shadow-indigo-500/25 group-hover:scale-105 transition-transform">
              <Brain className="w-6 h-6 text-white" />
            </div>
            <div>
              <span className="font-extrabold text-xl tracking-tight text-white flex items-center gap-1.5 font-outfit">
                LEARN<span className="gradient-text">-X</span>
                <span className="text-[10px] uppercase font-bold tracking-widest px-1.5 py-0.5 rounded bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
                  AI MVP
                </span>
              </span>
              <p className="text-[11px] text-slate-400 font-medium">Root-Cause Learning Diagnosis</p>
            </div>
          </Link>

          {/* Navigation & User Profile */}
          <div className="flex items-center gap-4">
            {user ? (
              <div className="flex items-center gap-4">
                <div className="hidden sm:flex items-center gap-2 px-3 py-1.5 rounded-xl bg-slate-900 border border-slate-800 text-xs">
                  <div className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
                  <span className="text-slate-300 font-medium">{user.name}</span>
                  <span className="text-slate-500 capitalize">({user.role})</span>
                </div>

                {user.role === 'student' ? (
                  <Link to="/student/dashboard">
                    <Button variant="secondary" size="sm" icon={Brain}>
                      Student Hub
                    </Button>
                  </Link>
                ) : (
                  <Link to="/teacher/dashboard">
                    <Button variant="secondary" size="sm" icon={GraduationCap}>
                      Teacher Portal
                    </Button>
                  </Link>
                )}

                <Button variant="ghost" size="sm" icon={LogOut} onClick={handleLogout}>
                  Logout
                </Button>
              </div>
            ) : (
              <div className="flex items-center gap-3">
                <Link to="/login">
                  <Button variant="ghost" size="sm">Sign In</Button>
                </Link>
                <Link to="/login">
                  <Button variant="gradient" size="sm" icon={Sparkles}>Try Demo</Button>
                </Link>
              </div>
            )}
          </div>
        </div>
      </div>
    </header>
  );
};
