import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../services/api';
import { FileCheck2, ArrowLeft, ArrowRight, CheckCircle2, Zap, Brain, AlertCircle } from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';

export const Assessment = () => {
  const navigate = useNavigate();
  const [assessment, setAssessment] = useState(null);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [selectedAnswers, setSelectedAnswers] = useState({});
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    startNewAssessment();
  }, []);

  const startNewAssessment = async () => {
    try {
      setLoading(true);
      setError('');
      const data = await api.startAssessment();
      setAssessment(data);
    } catch (err) {
      console.error(err);
      setError(err.message || 'Failed to initialize assessment questions.');
    } finally {
      setLoading(false);
    }
  };

  const handleSelectOption = (questionId, optionKey) => {
    setSelectedAnswers((prev) => ({
      ...prev,
      [questionId]: optionKey,
    }));
  };

  const handleQuickFillDemo = () => {
    if (!assessment?.questions) return;
    
    // Predetermined Rahul Demo mistake pattern:
    // Correct on Numbers, mixed/wrong on Fractions, wrong on Ratio, Percentage, P&L
    const filled = {};
    assessment.questions.forEach((q, idx) => {
      // Intentionally make mistakes on Ratio, Percentage, Profit & Loss questions
      if (q.concept_name === 'Numbers') {
        filled[q.id] = 'a'; // correct
      } else if (q.concept_name === 'Fractions') {
        filled[q.id] = idx % 2 === 0 ? 'a' : 'c'; // 50% errors
      } else {
        // Ratio, Percentage, Profit & Loss -> wrong answers
        filled[q.id] = 'c'; // deliberate incorrect option
      }
    });

    setSelectedAnswers(filled);
  };

  const handleSubmit = async () => {
    if (!assessment) return;

    const answersPayload = Object.keys(selectedAnswers).map((qId) => ({
      question_id: parseInt(qId),
      selected_answer: selectedAnswers[qId],
    }));

    if (answersPayload.length < assessment.questions.length) {
      if (!window.confirm(`You have answered ${answersPayload.length} of ${assessment.questions.length} questions. Submit anyway?`)) {
        return;
      }
    }

    try {
      setSubmitting(true);
      const res = await api.submitAssessment(assessment.assessment_id, answersPayload);
      navigate(`/student/results?id=${res.assessment_id}`);
    } catch (err) {
      console.error(err);
      setError(err.message || 'Failed to submit assessment.');
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-24">
        <div className="flex items-center gap-3 text-indigo-400">
          <Brain className="w-6 h-6 animate-pulse" />
          <span className="text-sm font-medium">Generating Mathematics Assessment...</span>
        </div>
      </div>
    );
  }

  if (error || !assessment) {
    return (
      <div className="p-6 rounded-2xl glass-panel border border-rose-500/20 text-rose-400 text-sm">
        {error || 'Assessment not available.'}
      </div>
    );
  }

  const currentQ = assessment.questions[currentIndex];
  const totalQ = assessment.questions.length;
  const answeredCount = Object.keys(selectedAnswers).length;

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      {/* Header Bar */}
      <div className="flex items-center justify-between glass-panel p-4 rounded-2xl border border-slate-800">
        <div>
          <span className="text-[10px] uppercase font-bold text-indigo-400 tracking-wider">Diagnostic Test</span>
          <h1 className="text-lg font-bold text-white font-outfit">{assessment.title}</h1>
        </div>

        {/* Quick Demo Fill Button */}
        <Button
          variant="outline"
          size="sm"
          icon={Zap}
          onClick={handleQuickFillDemo}
          className="border-purple-500/30 text-purple-300 hover:bg-purple-950/30 text-xs"
        >
          Auto-Fill Rahul's Pattern
        </Button>
      </div>

      {/* Progress Bar */}
      <div className="space-y-1.5">
        <div className="flex items-center justify-between text-xs text-slate-400">
          <span>Question {currentIndex + 1} of {totalQ}</span>
          <span>{answeredCount} of {totalQ} Answered</span>
        </div>
        <div className="w-full bg-slate-900 rounded-full h-2 overflow-hidden border border-slate-800">
          <div
            className="bg-indigo-500 h-2 rounded-full transition-all duration-300"
            style={{ width: `${((currentIndex + 1) / totalQ) * 100}%` }}
          />
        </div>
      </div>

      {/* Question Card */}
      <Card className="border-indigo-500/20">
        <div className="flex items-center justify-between mb-4">
          <span className="text-xs font-semibold text-indigo-400 uppercase tracking-wider">
            Concept: {currentQ.concept_name || 'Mathematics'}
          </span>
          <span className="text-[11px] px-2 py-0.5 rounded bg-slate-800 text-slate-400 capitalize">
            {currentQ.difficulty}
          </span>
        </div>

        <h3 className="text-lg font-bold text-slate-100 font-outfit leading-snug mb-6">
          {currentQ.question_text}
        </h3>

        {/* Options Grid */}
        <div className="space-y-3">
          {['a', 'b', 'c', 'd'].map((optionKey) => {
            const optionText = currentQ[`option_${optionKey}`];
            const isSelected = selectedAnswers[currentQ.id] === optionKey;

            return (
              <button
                key={optionKey}
                type="button"
                onClick={() => handleSelectOption(currentQ.id, optionKey)}
                className={`w-full p-4 rounded-xl text-left border transition-all flex items-center justify-between ${
                  isSelected
                    ? 'bg-indigo-600/20 border-indigo-500 text-white shadow-lg shadow-indigo-500/10'
                    : 'bg-slate-900/60 border-slate-800 text-slate-300 hover:border-slate-700 hover:bg-slate-900'
                }`}
              >
                <div className="flex items-center gap-3">
                  <span className={`w-7 h-7 rounded-lg flex items-center justify-center font-bold text-xs ${
                    isSelected ? 'bg-indigo-600 text-white' : 'bg-slate-800 text-slate-400'
                  }`}>
                    {optionKey.toUpperCase()}
                  </span>
                  <span className="text-sm font-medium">{optionText}</span>
                </div>

                {isSelected && <CheckCircle2 className="w-5 h-5 text-indigo-400" />}
              </button>
            );
          })}
        </div>
      </Card>

      {/* Bottom Navigation & Submit Controls */}
      <div className="flex items-center justify-between pt-2">
        <Button
          variant="secondary"
          size="md"
          icon={ArrowLeft}
          onClick={() => setCurrentIndex((prev) => Math.max(0, prev - 1))}
          disabled={currentIndex === 0}
        >
          Previous
        </Button>

        {currentIndex < totalQ - 1 ? (
          <Button
            variant="primary"
            size="md"
            icon={ArrowRight}
            onClick={() => setCurrentIndex((prev) => Math.min(totalQ - 1, prev + 1))}
          >
            Next
          </Button>
        ) : (
          <Button
            variant="gradient"
            size="md"
            icon={CheckCircle2}
            onClick={handleSubmit}
            disabled={submitting}
          >
            {submitting ? 'Evaluating...' : 'Submit Assessment'}
          </Button>
        )}
      </div>
    </div>
  );
};
