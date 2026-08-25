import React from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import {
  LayoutDashboard,
  FileCheck2,
  GitBranch,
  BookOpenCheck,
  RotateCcw,
  TrendingUp,
  Users,
  GraduationCap,
  Sparkles,
  Zap,
} from 'lucide-react';

export const Sidebar = () => {
  const { user } = useAuth();
  const location = useLocation();

  if (!user) return null;

  const studentLinks = [
    { to: '/student/dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { to: '/student/assessment', label: 'Take Assessment', icon: FileCheck2 },
    { to: '/student/diagnosis', label: 'AI Diagnosis', icon: GitBranch },
    { to: '/student/learning', label: 'Personalized Practice', icon: BookOpenCheck },
    { to: '/student/retest', label: 'Mini Re-Test', icon: RotateCcw },
    { to: '/student/improvement', label: 'Verify Improvement', icon: TrendingUp },
  ];

  const teacherLinks = [
    { to: '/teacher/dashboard', label: 'Class Overview', icon: LayoutDashboard },
    { to: '/teacher/students', label: 'Student Roster', icon: Users },
    { to: '/teacher/concepts', label: 'Concept Heatmap', icon: GitBranch },
  ];

  const links = user.role === 'teacher' ? teacherLinks : studentLinks;

  return (
    <aside className="w-64 flex-shrink-0 hidden md:block bg-slate-950/60 border-r border-slate-800/80 p-4 min-h-[calc(100vh-4rem)]">
      <div className="space-y-6">
        <div>
          <h2 className="px-3 text-[11px] font-bold uppercase tracking-wider text-slate-500 mb-3">
            {user.role === 'teacher' ? 'Teacher Portal' : 'Learning Loop'}
          </h2>
          <nav className="space-y-1">
            {links.map((link) => {
              const Icon = link.icon;
              const isActive = location.pathname.startsWith(link.to);

              return (
                <NavLink
                  key={link.to}
                  to={link.to}
                  className={({ isActive }) =>
                    `flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all ${
                      isActive
                        ? 'bg-indigo-600/20 text-indigo-300 border border-indigo-500/30 shadow-md shadow-indigo-500/10'
                        : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900/60'
                    }`
                  }
                >
                  <Icon className={`w-4 h-4 ${isActive ? 'text-indigo-400' : 'text-slate-500'}`} />
                  <span>{link.label}</span>
                </NavLink>
              );
            })}
          </nav>
        </div>

        {/* Demo Callout Card */}
        <div className="glass-panel p-4 rounded-xl border border-indigo-500/20 bg-gradient-to-b from-indigo-950/30 to-slate-900/50">
          <div className="flex items-center gap-2 text-indigo-400 text-xs font-bold uppercase tracking-wider mb-1">
            <Zap className="w-3.5 h-3.5" />
            <span>SIH Hackathon Demo</span>
          </div>
          <p className="text-xs text-slate-300 leading-relaxed mt-1">
            <strong>Targeted Loop:</strong> Numbers → Fractions → Ratio → Percentage → Profit & Loss
          </p>
        </div>
      </div>
    </aside>
  );
};
