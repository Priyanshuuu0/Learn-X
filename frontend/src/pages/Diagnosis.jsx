import React, { useState, useEffect } from 'react';
import { useSearchParams, Link } from 'react-router-dom';
import { api } from '../services/api';
import {
  GitBranch,
  Brain,
  Sparkles,
  ArrowRight,
  CheckCircle2,
  AlertTriangle,
  BookOpen,
  Info,
  ShieldCheck,
  Award
} from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { KnowledgeGraphViz } from '../components/KnowledgeGraphViz';

export const Diagnosis = () => {
  const [searchParams] = useSearchParams();
  const assessmentId = searchParams.get('id');

  const [diagnosisData, setDiagnosisData] = useState(null);
  const [graphData, setGraphData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    runOrFetchDiagnosis();
  }, [assessmentId]);

  const runOrFetchDiagnosis = async () => {
    try {
      setLoading(true);
      setError('');

      let res;
      if (assessmentId) {
        res = await api.runDiagnosis(assessmentId);
      } else {
        // Fetch student's latest diagnosis or mock demo diagnosis
        const assessments = await api.getStudentAssessments();
        if (assessments && assessments.length > 0) {
          res = await api.runDiagnosis(assessments[0].id);
        } else {
          // Default fallback demo diagnosis for Rahul
          res = {
            diagnosis: {
              id: 1,
              root_concept_name: "Fractions",
              root_concept_id: 2,
              confidence: 82,
              confidence_label: "high",
              reason: "The student made repeated errors in ratio and percentage questions, both of which depend on fractional and proportional reasoning.",
              detected_weaknesses: [
                { concept_name: "Ratio", error_count: 3, error_rate: 75, severity: "high" },
                { concept_name: "Percentage", error_count: 4, error_rate: 80, severity: "high" },
                { concept_name: "Profit & Loss", error_count: 4, error_rate: 80, severity: "high" },
              ],
              patterns: [
                {
                  pattern_type: "cascade_failure",
                  description: "Errors detected across dependent topics: Ratio, Percentage, Profit & Loss.",
                  affected_concepts: ["Ratio", "Percentage", "Profit & Loss"],
                  evidence_score: 0.85,
                }
              ],
              prerequisite_chain: ["Numbers", "Fractions", "Ratio", "Percentage", "Profit & Loss"],
            }
          };
        }
      }

      setDiagnosisData(res.diagnosis || res);

      // Fetch knowledge graph
      try {
        const kg = await api.getMyKnowledgeGraph();
        setGraphData(kg);
      } catch (kgErr) {
        console.log("Using default KG data");
      }

    } catch (err) {
      console.error(err);
      setError(err.message || 'Failed to generate AI diagnosis.');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-24">
        <div className="flex items-center gap-3 text-purple-400">
          <Brain className="w-8 h-8 animate-pulse" />
          <span className="text-base font-semibold">AI Root-Cause Pipeline Executing...</span>
        </div>
      </div>
    );
  }

  if (error || !diagnosisData) {
    return (
      <div className="p-6 rounded-2xl glass-panel border border-rose-500/20 text-rose-400 text-sm">
        {error || 'Diagnosis unavailable.'}
      </div>
    );
  }

  const diag = diagnosisData;

  const pipelineSteps = [
    { title: "Mistakes Detected", status: "Errors in Ratio, Percentage, P&L", color: "border-rose-500/40 text-rose-300" },
    { title: "Pattern Identified", status: "Cascade failure along prerequisite chain", color: "border-amber-500/40 text-amber-300" },
    { title: "Prerequisite Checked", status: "Ancestors evaluated in Knowledge Graph", color: "border-blue-500/40 text-blue-300" },
    { title: "Probable Root Cause", status: `Diagnosed Gap: ${diag.root_concept_name}`, color: "border-purple-500/60 text-purple-200 bg-purple-950/40 font-bold" },
    { title: "Recommended Intervention", status: "Targeted Fractions Mastery Module", color: "border-emerald-500/40 text-emerald-300" },
  ];

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      {/* Top Banner */}
      <div className="glass-panel p-6 rounded-3xl border border-purple-500/30 bg-gradient-to-r from-purple-950/40 via-indigo-950/40 to-slate-900 flex flex-col sm:flex-row sm:items-center justify-between gap-6">
        <div>
          <span className="text-xs font-bold uppercase tracking-wider text-purple-400 flex items-center gap-1.5">
            <Sparkles className="w-4 h-4" />
            Explainable AI Diagnosis Report
          </span>
          <h1 className="text-2xl font-extrabold text-white font-outfit mt-1">
            Root Cause: <span className="gradient-text">{diag.root_concept_name}</span>
          </h1>
          <p className="text-slate-300 text-xs mt-1">
            Probable underlying prerequisite gap identified behind downstream test errors.
          </p>
        </div>

        <Link to="/student/learning">
          <Button variant="gradient" size="lg" icon={BookOpen}>
            Start Targeted Intervention
          </Button>
        </Link>
      </div>

      {/* Visually Impressive 5-Step Pipeline Flow */}
      <Card title="AI Diagnostic Reasoning Pipeline" subtitle="How LEARN-X traced the root cause">
        <div className="grid grid-cols-1 sm:grid-cols-5 gap-3">
          {pipelineSteps.map((step, idx) => (
            <div key={idx} className={`p-3 rounded-xl border text-center space-y-1 ${step.color}`}>
              <div className="text-[10px] uppercase font-bold text-slate-400">Step {idx + 1}</div>
              <div className="font-bold font-outfit text-xs text-slate-100">{step.title}</div>
              <div className="text-[11px] leading-tight">{step.status}</div>
            </div>
          ))}
        </div>
      </Card>

      {/* Knowledge Graph Visualization */}
      <KnowledgeGraphViz
        graphData={graphData}
        rootConceptName={diag.root_concept_name}
      />

      {/* Diagnosis Score & Reasoning Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Confidence Gauge */}
        <Card className="text-center">
          <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">AI Confidence Score</span>
          <div className="text-4xl font-extrabold text-purple-400 font-outfit my-3">
            {diag.confidence}%
          </div>
          <Badge variant="root" className="mx-auto">
            {diag.confidence_label} confidence
          </Badge>
          <p className="text-[11px] text-slate-400 mt-4 leading-relaxed">
            Calculated from error frequency, prerequisite coverage, mistake type consistency, and difficulty signals.
          </p>
        </Card>

        {/* Explainable AI Reason */}
        <Card title="Diagnostic Explanation" className="md:col-span-2">
          <p className="text-sm text-slate-200 leading-relaxed bg-slate-900/80 p-4 rounded-xl border border-slate-800">
            "{diag.reason}"
          </p>

          <div className="mt-4 flex items-center gap-2 text-xs text-slate-400">
            <Info className="w-4 h-4 text-purple-400 flex-shrink-0" />
            <span>Note: This is an <strong>explainable AI inference</strong> based on prerequisite relationships, not an absolute psychological diagnosis.</span>
          </div>
        </Card>
      </div>

      {/* Identified Concept Weaknesses */}
      {diag.detected_weaknesses && (
        <Card title="Detected Downstream Weaknesses" subtitle="Errors caused by the root gap">
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            {diag.detected_weaknesses.map((w, idx) => (
              <div key={idx} className="p-3 rounded-xl bg-slate-900 border border-slate-800">
                <div className="flex items-center justify-between text-xs mb-1">
                  <span className="font-bold text-slate-200">{w.concept_name}</span>
                  <Badge variant="weak">{w.severity}</Badge>
                </div>
                <div className="text-[11px] text-slate-400">
                  {w.error_count} errors ({w.error_rate}% error rate)
                </div>
              </div>
            ))}
          </div>
        </Card>
      )}

      {/* Next Step CTA */}
      <div className="p-6 rounded-3xl glass-panel border border-indigo-500/30 text-center space-y-4">
        <h3 className="text-lg font-bold text-white font-outfit">Ready to Repair Your Learning Gap?</h3>
        <p className="text-xs text-slate-300 max-w-md mx-auto">
          Access customized explanation materials, worked examples, and practice questions for <strong>{diag.root_concept_name}</strong>.
        </p>
        <Link to="/student/learning">
          <Button variant="gradient" size="lg" icon={BookOpen}>
            Go to Personalized Learning
          </Button>
        </Link>
      </div>
    </div>
  );
};
