import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { api } from '../services/api';
import { User, FileCheck2, GitBranch, BookOpen, RotateCcw, ArrowLeft, Brain, TrendingUp } from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { KnowledgeGraphViz } from '../components/KnowledgeGraphViz';

export const TeacherStudentDetail = () => {
  const { studentId } = useParams();
  const [student, setStudent] = useState(null);
  const [graphData, setGraphData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchStudentDetail();
  }, [studentId]);

  const fetchStudentDetail = async () => {
    try {
      setLoading(true);
      setError('');
      const data = await api.getTeacherStudentDetail(studentId);
      setStudent(data);

      try {
        const kg = await api.getStudentKnowledgeGraph(studentId);
        setGraphData(kg);
      } catch (kgErr) {
        console.log("Failed to load student KG");
      }
    } catch (err) {
      console.error(err);
      setError('Failed to load student details.');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-24">
        <div className="flex items-center gap-3 text-purple-400">
          <Brain className="w-8 h-8 animate-pulse" />
          <span className="text-base font-semibold">Loading Student Learning Profile...</span>
        </div>
      </div>
    );
  }

  if (error || !student) {
    return (
      <div className="p-6 rounded-2xl glass-panel border border-rose-500/20 text-rose-400 text-sm">
        {error || 'Student not found.'}
      </div>
    );
  }

  const latestDiagnosis = student.diagnoses?.[0];

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      {/* Back Button */}
      <Link to="/teacher/dashboard">
        <Button variant="ghost" size="sm" icon={ArrowLeft}>
          Back to Class Overview
        </Button>
      </Link>

      {/* Student Profile Top Banner */}
      <div className="glass-panel p-6 rounded-3xl border border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-6">
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-2xl bg-indigo-600/30 border border-indigo-500/30 flex items-center justify-center text-indigo-300 font-bold text-xl font-outfit">
            {student.student_name.substring(0, 2).toUpperCase()}
          </div>
          <div>
            <h1 className="text-2xl font-extrabold text-white font-outfit">{student.student_name}</h1>
            <p className="text-xs text-slate-400 mt-0.5">{student.email} • {student.class_name}</p>
          </div>
        </div>

        <div className="flex items-center gap-4">
          <div className="text-right">
            <span className="text-[10px] uppercase font-bold text-slate-400">Overall Mastery</span>
            <div className="text-2xl font-extrabold text-indigo-400 font-outfit">{student.overall_mastery}%</div>
          </div>
        </div>
      </div>

      {/* Student Knowledge Graph View */}
      <KnowledgeGraphViz
        graphData={graphData}
        rootConceptName={latestDiagnosis?.root_cause || "Fractions"}
      />

      {/* Concept Breakdown */}
      <Card title="Per-Concept Mastery Profile" subtitle="Student accuracy by topic">
        <div className="grid grid-cols-1 sm:grid-cols-5 gap-3">
          {student.concept_mastery?.map((cm, idx) => (
            <div key={idx} className="p-3 rounded-xl bg-slate-900 border border-slate-800 text-center space-y-1">
              <div className="text-xs font-bold text-slate-300">{cm.concept_name}</div>
              <div className="text-xl font-extrabold text-white font-outfit">{cm.mastery}%</div>
              <Badge variant={cm.status}>{cm.status}</Badge>
            </div>
          ))}
        </div>
      </Card>

      {/* Diagnoses & Interventions */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card title="AI Diagnoses History" subtitle="Identified root cause prerequisite gaps">
          {student.diagnoses?.length === 0 ? (
            <div className="text-slate-400 text-xs text-center py-4">No diagnoses logged yet.</div>
          ) : (
            <div className="space-y-3">
              {student.diagnoses?.map((d, i) => (
                <div key={i} className="p-3 rounded-xl bg-slate-900 border border-slate-800 space-y-1 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-slate-200">Root Gap: {d.root_cause}</span>
                    <Badge variant="root">{d.confidence}% Confidence</Badge>
                  </div>
                  <p className="text-slate-400 text-[11px] leading-relaxed">{d.reason}</p>
                </div>
              ))}
            </div>
          )}
        </Card>

        <Card title="Assigned Interventions" subtitle="Targeted learning recovery modules">
          {student.interventions?.length === 0 ? (
            <div className="text-slate-400 text-xs text-center py-4">No interventions assigned yet.</div>
          ) : (
            <div className="space-y-3">
              {student.interventions?.map((iv, i) => (
                <div key={i} className="p-3 rounded-xl bg-slate-900 border border-slate-800 space-y-1 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-slate-200">{iv.concept} Module</span>
                    <Badge variant={iv.completed ? 'strong' : 'weak'}>
                      {iv.completed ? 'Completed' : 'Pending'}
                    </Badge>
                  </div>
                  <p className="text-slate-400 text-[11px] leading-relaxed">{iv.recommendation}</p>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>

      {/* Assessment History */}
      <Card title="Assessment History" subtitle="All tests completed by this student">
        <div className="divide-y divide-slate-800">
          {student.assessments?.map((a, i) => (
            <div key={i} className="py-3 flex items-center justify-between text-xs">
              <div>
                <span className="font-bold text-slate-200">{a.title}</span>
                <div className="text-slate-400 text-[11px] mt-0.5">{a.created_at ? new Date(a.created_at).toLocaleDateString() : 'Recent'}</div>
              </div>
              <div className="font-bold text-indigo-300 text-sm">{a.score}%</div>
            </div>
          ))}
        </div>
      </Card>
    </div>
  );
};
