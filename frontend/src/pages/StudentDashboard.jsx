import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { api } from '../services/api';
import {
  Brain,
  FileCheck2,
  GitBranch,
  TrendingUp,
  AlertTriangle,
  CheckCircle2,
  ArrowRight,
  Sparkles,
  BookOpen,
  Award
} from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';

export const StudentDashboard = () => {
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    fetchDashboard();
  }, []);

  const fetchDashboard = async () => {
    try {
      setLoading(true);
      const data = await api.getStudentDashboard();
      setDashboard(data);
    } catch (err) {
      console.error(err);
      setError('Failed to load dashboard data.');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-24">
        <div className="flex items-center gap-3 text-indigo-400">
          <Brain className="w-6 h-6 animate-pulse" />
          <span className="text-sm font-medium">Loading Student Dashboard...</span>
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

  return (
    <div className="space-y-8">
      {/* Dashboard Top Banner / Welcome */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 glass-panel p-6 rounded-3xl border border-slate-800">
        <div>
          <span className="text-xs font-bold uppercase tracking-wider text-indigo-400">Student Portal</span>
          <h1 className="text-2xl font-extrabold text-white font-outfit mt-0.5">
            Welcome back, {dashboard?.student_name}!
          </h1>
          <p className="text-slate-400 text-xs mt-1">
            Mathematics Root-Cause Learning Hub
          </p>
        </div>

        <Link to="/student/assessment">
          <Button variant="gradient" icon={FileCheck2}>
            Start New Assessment
          </Button>
        </Link>
      </div>

      {/* Recommended Action CTA Banner */}
      {dashboard?.recommended_action && (
        <div className="p-4 rounded-2xl bg-gradient-to-r from-indigo-900/40 via-purple-900/30 to-slate-900 border border-indigo-500/30 flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-lg shadow-indigo-500/10">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-indigo-600/30 border border-indigo-400/30 flex items-center justify-center text-indigo-300 flex-shrink-0">
              <Sparkles className="w-5 h-5 animate-pulse" />
            </div>
            <div>
              <span className="text-[10px] uppercase font-bold text-indigo-300 tracking-wider">Recommended Next Step</span>
              <p className="text-sm font-semibold text-white">{dashboard.recommended_action}</p>
            </div>
          </div>

          <Link to="/student/assessment">
            <Button variant="secondary" size="sm" icon={ArrowRight}>
              Continue Loop
            </Button>
          </Link>
        </div>
      )}

      {/* Metrics Row */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-6">
        <Card>
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-semibold text-slate-400">Overall Concept Mastery</span>
            <Award className="w-4 h-4 text-indigo-400" />
          </div>
          <div className="text-3xl font-extrabold text-white font-outfit">
            {dashboard?.overall_mastery}%
          </div>
          <div className="w-full bg-slate-800 rounded-full h-2 mt-3 overflow-hidden">
            <div
              className="bg-gradient-to-r from-indigo-500 to-purple-500 h-2 rounded-full transition-all duration-500"
              style={{ width: `${dashboard?.overall_mastery || 0}%` }}
            />
          </div>
        </Card>

        <Card>
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-semibold text-slate-400">Recent Test Score</span>
            <TrendingUp className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="text-3xl font-extrabold text-white font-outfit">
            {dashboard?.recent_score != null ? `${dashboard.recent_score}%` : 'N/A'}
          </div>
          <p className="text-[11px] text-slate-400 mt-2">
            {dashboard?.recent_score != null ? 'Last assessment accuracy' : 'No assessment taken yet'}
          </p>
        </Card>

        <Card>
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-semibold text-slate-400">Assessments Completed</span>
            <FileCheck2 className="w-4 h-4 text-purple-400" />
          </div>
          <div className="text-3xl font-extrabold text-white font-outfit">
            {dashboard?.total_assessments || 0}
          </div>
          <p className="text-[11px] text-slate-400 mt-2">Closed-loop tests logged</p>
        </Card>
      </div>

      {/* Concept Breakdown: Weak vs Strong */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Weak Concepts / Identified Gaps */}
        <Card
          title="Weak Concepts & Gaps"
          subtitle="Topics scoring below 60% requiring root-cause intervention"
          action={<Badge variant="weak">{dashboard?.weak_concepts?.length || 0} Gaps</Badge>}
        >
          {dashboard?.weak_concepts?.length === 0 ? (
            <div className="text-center py-6 text-slate-400 text-xs">
              <CheckCircle2 className="w-8 h-8 text-emerald-400 mx-auto mb-2" />
              No severe concept gaps detected! Excellent job.
            </div>
          ) : (
            <div className="space-y-3">
              {dashboard?.weak_concepts?.map((c, i) => (
                <div key={i} className="p-3 rounded-xl bg-rose-950/20 border border-rose-500/20 flex items-center justify-between">
                  <div>
                    <span className="text-sm font-bold text-slate-200">{c.concept_name}</span>
                    <div className="text-[11px] text-rose-400 mt-0.5">Mastery: {c.mastery_level}%</div>
                  </div>
                  <Link to="/student/diagnosis">
                    <Button variant="outline" size="sm" icon={GitBranch}>
                      Diagnose
                    </Button>
                  </Link>
                </div>
              ))}
            </div>
          )}
        </Card>

        {/* Strong Concepts */}
        <Card
          title="Mastered Concepts"
          subtitle="Topics where score exceeds 60%"
          action={<Badge variant="strong">{dashboard?.strong_concepts?.length || 0} Mastered</Badge>}
        >
          {dashboard?.strong_concepts?.length === 0 ? (
            <div className="text-center py-6 text-slate-400 text-xs">
              Take an assessment to build your strength profile.
            </div>
          ) : (
            <div className="space-y-3">
              {dashboard?.strong_concepts?.map((c, i) => (
                <div key={i} className="p-3 rounded-xl bg-emerald-950/20 border border-emerald-500/20 flex items-center justify-between">
                  <div>
                    <span className="text-sm font-bold text-slate-200">{c.concept_name}</span>
                    <div className="text-[11px] text-emerald-400 mt-0.5">Mastery: {c.mastery_level}%</div>
                  </div>
                  <Badge variant="strong">Mastered</Badge>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>

      {/* Recent Assessments History */}
      <Card title="Assessment History" subtitle="Your past diagnostic attempts and closed loops">
        {dashboard?.recent_assessments?.length === 0 ? (
          <div className="text-center py-8 text-slate-400 text-sm">
            You haven't completed any assessments yet.
            <div className="mt-3">
              <Link to="/student/assessment">
                <Button variant="gradient" size="sm">Take Mathematics Assessment</Button>
              </Link>
            </div>
          </div>
        ) : (
          <div className="divide-y divide-slate-800">
            {dashboard?.recent_assessments?.map((a, idx) => (
              <div key={idx} className="py-3 flex items-center justify-between text-xs sm:text-sm">
                <div>
                  <span className="font-bold text-slate-200">{a.title}</span>
                  <div className="text-slate-400 text-[11px] mt-0.5">
                    {a.correct_count} / {a.total_questions} Correct ({a.score}%)
                  </div>
                </div>

                <div className="flex items-center gap-2">
                  <Link to={`/student/results?id=${a.id}`}>
                    <Button variant="outline" size="sm">View Results</Button>
                  </Link>
                  <Link to={`/student/diagnosis?id=${a.id}`}>
                    <Button variant="secondary" size="sm" icon={GitBranch}>AI Diagnosis</Button>
                  </Link>
                </div>
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
};
