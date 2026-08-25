import React, { useState, useEffect } from 'react';
import { useSearchParams, Link, useNavigate } from 'react-router-dom';
import { api } from '../services/api';
import {
  FileCheck2,
  GitBranch,
  CheckCircle2,
  XCircle,
  Brain,
  ArrowRight,
  Sparkles,
  BarChart2,
  Award
} from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';

export const Results = () => {
  const [searchParams] = useSearchParams();
  const assessmentId = searchParams.get('id');
  const navigate = useNavigate();

  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    if (assessmentId) {
      fetchResults(assessmentId);
    }
  }, [assessmentId]);

  const fetchResults = async (id) => {
    try {
      setLoading(true);
      const data = await api.getAssessmentResults(id);
      setResults(data);
    } catch (err) {
      console.error(err);
      setError('Failed to load assessment results.');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-24">
        <div className="flex items-center gap-3 text-indigo-400">
          <Brain className="w-6 h-6 animate-pulse" />
          <span className="text-sm font-medium">Evaluating Assessment Results...</span>
        </div>
      </div>
    );
  }

  if (error || !results) {
    return (
      <div className="p-6 rounded-2xl glass-panel border border-rose-500/20 text-rose-400 text-sm">
        {error || 'No results available.'}
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      {/* Top Banner & AI Diagnosis CTA */}
      <div className="glass-panel p-6 rounded-3xl border border-indigo-500/30 flex flex-col sm:flex-row sm:items-center justify-between gap-6 bg-gradient-to-r from-indigo-950/40 to-slate-900">
        <div>
          <span className="text-xs font-bold uppercase tracking-wider text-indigo-400">Assessment Completed</span>
          <h1 className="text-2xl font-extrabold text-white font-outfit mt-0.5">{results.title}</h1>
          <p className="text-slate-400 text-xs mt-1">
            Score: <strong className="text-white">{results.score}%</strong> ({results.correct_count} of {results.total_questions} correct)
          </p>
        </div>

        <Link to={`/student/diagnosis?id=${results.assessment_id}`}>
          <Button variant="gradient" size="lg" icon={GitBranch}>
            Run AI Root-Cause Diagnosis
          </Button>
        </Link>
      </div>

      {/* Score Overview Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-6">
        <Card>
          <div className="text-xs text-slate-400 font-semibold mb-1">Total Accuracy</div>
          <div className="text-3xl font-extrabold text-white font-outfit">{results.score}%</div>
          <div className="w-full bg-slate-800 rounded-full h-2 mt-3 overflow-hidden">
            <div
              className={`h-2 rounded-full ${
                results.score >= 75 ? 'bg-emerald-500' : results.score >= 50 ? 'bg-amber-500' : 'bg-rose-500'
              }`}
              style={{ width: `${results.score}%` }}
            />
          </div>
        </Card>

        <Card>
          <div className="text-xs text-slate-400 font-semibold mb-1">Correct Answers</div>
          <div className="text-3xl font-extrabold text-emerald-400 font-outfit">
            {results.correct_count} / {results.total_questions}
          </div>
          <p className="text-[11px] text-slate-400 mt-2">Questions answered correctly</p>
        </Card>

        <Card>
          <div className="text-xs text-slate-400 font-semibold mb-1">Incorrect Answers</div>
          <div className="text-3xl font-extrabold text-rose-400 font-outfit">
            {results.total_questions - results.correct_count} / {results.total_questions}
          </div>
          <p className="text-[11px] text-slate-400 mt-2">Potential prerequisite gaps</p>
        </Card>
      </div>

      {/* Concept Breakdown Table */}
      <Card title="Concept Performance Breakdown" subtitle="Accuracy grouped by topic">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          {results.concept_scores?.map((cs, idx) => (
            <div key={idx} className="p-4 rounded-xl bg-slate-900 border border-slate-800 space-y-2">
              <div className="flex items-center justify-between text-xs">
                <span className="font-bold text-slate-200">{cs.concept_name}</span>
                <Badge variant={cs.score >= 75 ? 'strong' : cs.score >= 50 ? 'moderate' : 'weak'}>
                  {cs.score}%
                </Badge>
              </div>
              <div className="text-[11px] text-slate-400">
                {cs.correct} of {cs.total} correct
              </div>
              <div className="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
                <div
                  className={`h-1.5 rounded-full ${
                    cs.score >= 75 ? 'bg-emerald-500' : cs.score >= 50 ? 'bg-amber-500' : 'bg-rose-500'
                  }`}
                  style={{ width: `${cs.score}%` }}
                />
              </div>
            </div>
          ))}
        </div>
      </Card>

      {/* Detailed Question Review */}
      <Card title="Detailed Question Review" subtitle="Inspect mistakes and explanations">
        <div className="space-y-4">
          {results.answers?.map((ans, i) => (
            <div
              key={i}
              className={`p-4 rounded-xl border ${
                ans.is_correct
                  ? 'bg-emerald-950/10 border-emerald-500/20'
                  : 'bg-rose-950/10 border-rose-500/20'
              }`}
            >
              <div className="flex items-start justify-between gap-4 mb-2">
                <div className="flex items-center gap-2">
                  {ans.is_correct ? (
                    <CheckCircle2 className="w-5 h-5 text-emerald-400 flex-shrink-0" />
                  ) : (
                    <XCircle className="w-5 h-5 text-rose-400 flex-shrink-0" />
                  )}
                  <span className="text-xs font-bold text-slate-300">Q{i + 1}. [{ans.concept_name}]</span>
                </div>
                {!ans.is_correct && ans.mistake_type && (
                  <Badge variant="weak">{ans.mistake_type} mistake</Badge>
                )}
              </div>

              <p className="text-sm font-semibold text-slate-200 mb-2">{ans.question_text}</p>

              <div className="text-xs text-slate-400 space-y-1">
                <div>Selected: <strong className={ans.is_correct ? 'text-emerald-400' : 'text-rose-400'}>{ans.selected_answer?.toUpperCase()}</strong></div>
                {!ans.is_correct && <div>Correct: <strong className="text-emerald-400">{ans.correct_answer?.toUpperCase()}</strong></div>}
                {ans.explanation && (
                  <p className="text-slate-400 italic text-[11px] mt-2 pt-2 border-t border-slate-800">
                    Explanation: {ans.explanation}
                  </p>
                )}
              </div>
            </div>
          ))}
        </div>
      </Card>

      {/* Bottom Diagnosis Callout */}
      <div className="text-center p-8 rounded-3xl glass-panel border border-purple-500/30 bg-gradient-to-r from-purple-950/30 to-indigo-950/30 space-y-4">
        <Brain className="w-10 h-10 text-purple-400 mx-auto animate-bounce" />
        <h3 className="text-xl font-bold text-white font-outfit">Don't Stop Here — Find out WHY</h3>
        <p className="text-xs text-slate-300 max-w-lg mx-auto">
          LEARN-X AI can analyze your incorrect answers, trace prerequisite chains in the Knowledge Graph, and identify your root learning gap.
        </p>
        <Link to={`/student/diagnosis?id=${results.assessment_id}`}>
          <Button variant="gradient" size="lg" icon={Sparkles}>
            Generate Explainable AI Diagnosis
          </Button>
        </Link>
      </div>
    </div>
  );
};
