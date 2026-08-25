import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { api } from '../services/api';
import {
  Users,
  GraduationCap,
  GitBranch,
  AlertTriangle,
  CheckCircle2,
  TrendingUp,
  Brain,
  ArrowRight,
  Sparkles,
  BarChart2,
  Search
} from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';

export const TeacherDashboard = () => {
  const [dashboard, setDashboard] = useState(null);
  const [students, setStudents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    fetchTeacherData();
  }, []);

  const fetchTeacherData = async () => {
    try {
      setLoading(true);
      setError('');
      const data = await api.getTeacherDashboard();
      setDashboard(data);
      const studentList = await api.getTeacherStudents();
      setStudents(studentList);
    } catch (err) {
      console.error(err);
      setError('Failed to load teacher dashboard data.');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-24">
        <div className="flex items-center gap-3 text-purple-400">
          <GraduationCap className="w-8 h-8 animate-pulse" />
          <span className="text-base font-semibold">Loading Class Analytics Portal...</span>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-6 rounded-2xl glass-panel border border-rose-500/20 text-rose-400 text-sm">
        {error}
      </div>
    );
  }

  const overview = dashboard?.overview;
  const heatmap = dashboard?.concept_heatmap || [];
  const attentionStudents = dashboard?.attention_students || [];

  const filteredStudents = students.filter((s) =>
    s.student_name.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="space-y-8">
      {/* Top Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 glass-panel p-6 rounded-3xl border border-slate-800">
        <div>
          <span className="text-xs font-bold uppercase tracking-wider text-purple-400">Teacher Analytics Portal</span>
          <h1 className="text-2xl font-extrabold text-white font-outfit mt-0.5">
            Mathematics Class Overview
          </h1>
          <p className="text-slate-400 text-xs mt-1">
            Real-time concept heatmaps, root cause distribution, and student intervention tracking
          </p>
        </div>
      </div>

      {/* Class Overview Metric Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-4 gap-6">
        <Card>
          <div className="flex items-center justify-between text-xs text-slate-400 font-semibold mb-1">
            <span>Total Enrolled</span>
            <Users className="w-4 h-4 text-indigo-400" />
          </div>
          <div className="text-3xl font-extrabold text-white font-outfit">{overview?.total_students || 0}</div>
          <div className="text-[11px] text-slate-400 mt-2">Active students in Class 10</div>
        </Card>

        <Card>
          <div className="flex items-center justify-between text-xs text-slate-400 font-semibold mb-1">
            <span>Class Avg Score</span>
            <TrendingUp className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="text-3xl font-extrabold text-emerald-400 font-outfit">{overview?.average_score}%</div>
          <div className="text-[11px] text-slate-400 mt-2">Latest diagnostic test average</div>
        </Card>

        <Card>
          <div className="flex items-center justify-between text-xs text-slate-400 font-semibold mb-1">
            <span>Avg Concept Mastery</span>
            <Brain className="w-4 h-4 text-purple-400" />
          </div>
          <div className="text-3xl font-extrabold text-purple-400 font-outfit">{overview?.average_mastery}%</div>
          <div className="text-[11px] text-slate-400 mt-2">Class-wide knowledge score</div>
        </Card>

        <Card className="border-rose-500/20">
          <div className="flex items-center justify-between text-xs text-slate-400 font-semibold mb-1">
            <span>Needs Attention</span>
            <AlertTriangle className="w-4 h-4 text-rose-400" />
          </div>
          <div className="text-3xl font-extrabold text-rose-400 font-outfit">
            {overview?.students_needing_attention || 0}
          </div>
          <div className="text-[11px] text-rose-400 mt-2">Students below 50% threshold</div>
        </Card>
      </div>

      {/* Concept Heatmap Grid */}
      <Card
        title="Class Concept Heatmap"
        subtitle="Identifies how many students struggle with each prerequisite concept"
      >
        <div className="grid grid-cols-1 sm:grid-cols-5 gap-4">
          {heatmap.map((c, i) => (
            <div
              key={i}
              className={`p-4 rounded-xl border space-y-2 transition-all ${
                c.severity === 'critical'
                  ? 'bg-rose-950/30 border-rose-500/40 text-rose-200 shadow-lg shadow-rose-500/10'
                  : c.severity === 'warning'
                  ? 'bg-amber-950/30 border-amber-500/40 text-amber-200'
                  : 'bg-slate-900 border-slate-800 text-slate-300'
              }`}
            >
              <div className="text-xs font-bold uppercase tracking-wider">{c.concept_name}</div>
              <div className="text-2xl font-extrabold font-outfit">{c.average_mastery}%</div>
              <div className="text-[11px] opacity-80">
                {c.struggling_count} of {c.total_students} struggling
              </div>
            </div>
          ))}
        </div>
      </Card>

      {/* Student Roster Table */}
      <Card
        title="Student Roster & AI Diagnosis Summary"
        subtitle="Click any student to view their complete assessment history and root cause drill-down"
        action={
          <div className="relative">
            <Search className="w-4 h-4 text-slate-500 absolute left-3 top-2.5" />
            <input
              type="text"
              placeholder="Search student..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="bg-slate-900 border border-slate-800 rounded-xl pl-9 pr-3 py-1.5 text-xs text-white focus:outline-none focus:border-indigo-500"
            />
          </div>
        }
      >
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-800 text-slate-400">
                <th className="pb-3 font-semibold">Student Name</th>
                <th className="pb-3 font-semibold">Latest Score</th>
                <th className="pb-3 font-semibold">Overall Mastery</th>
                <th className="pb-3 font-semibold">Weakest Concept</th>
                <th className="pb-3 font-semibold">Diagnosed Root Cause</th>
                <th className="pb-3 font-semibold">Status</th>
                <th className="pb-3 font-semibold text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {filteredStudents.map((s, idx) => (
                <tr key={idx} className="hover:bg-slate-900/50 transition-colors">
                  <td className="py-3 font-bold text-slate-200">{s.student_name}</td>
                  <td className="py-3 text-slate-300">{s.latest_score != null ? `${s.latest_score}%` : 'N/A'}</td>
                  <td className="py-3 font-bold text-indigo-300">{s.overall_mastery}%</td>
                  <td className="py-3 text-slate-400">{s.weakest_concept || 'None'}</td>
                  <td className="py-3">
                    {s.root_cause ? (
                      <Badge variant="root">{s.root_cause}</Badge>
                    ) : (
                      <span className="text-slate-500">—</span>
                    )}
                  </td>
                  <td className="py-3">
                    <Badge variant={s.status === 'needs_attention' ? 'weak' : s.status === 'improving' ? 'moderate' : 'strong'}>
                      {s.status === 'needs_attention' ? 'Needs Attention' : s.status === 'improving' ? 'Improving' : 'On Track'}
                    </Badge>
                  </td>
                  <td className="py-3 text-right">
                    <Link to={`/teacher/student/${s.student_id}`}>
                      <Button variant="outline" size="sm" icon={ArrowRight}>
                        Drill Down
                      </Button>
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
};
