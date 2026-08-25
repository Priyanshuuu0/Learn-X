import React, { useState, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { api } from '../services/api';
import { RotateCcw, ArrowLeft, ArrowRight, CheckCircle2, Zap, Brain } from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';

export const Retest = () => {
  const [searchParams] = useSearchParams();
  const diagnosisId = searchParams.get('diagnosis_id') || 1;
  const navigate = useNavigate();

  const [retestData, setRetestData] = useState(null);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [selectedAnswers, setSelectedAnswers] = useState({});
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    startRetestSession();
  }, [diagnosisId]);

  const startRetestSession = async () => {
    try {
      setLoading(true);
      setError('');
      const data = await api.startRetest(diagnosisId);
      setRetestData(data);
    } catch (err) {
      console.log('Using default retest set');
      setRetestData({
        retest_id: 1,
        concept_name: 'Fractions',
        total_questions: 5,
        questions: [
          {
            id: 201,
            question_text: "What is 3/4 + 2/5 in simplest terms?",
            option_a: "5/9",
            option_b: "23/20",
            option_c: "11/20",
            option_d: "6/20",
          },
          {
            id: 202,
            question_text: "Calculate: (5/6) ÷ (2/3).",
            option_a: "5/9",
            option_b: "5/4",
            option_c: "10/18",
            option_d: "7/9",
          },
          {
            id: 203,
            question_text: "Which fraction is equivalent to 18/24?",
            option_a: "2/3",
            option_b: "3/4",
            option_c: "4/5",
            option_d: "9/12",
          },
          {
            id: 204,
            question_text: "Evaluate: 2 1/3 - 1 3/4.",
            option_a: "7/12",
            option_b: "5/12",
            option_c: "1 1/12",
            option_d: "2/3",
          },
          {
            id: 205,
            question_text: "Convert 7/8 into a decimal.",
            option_a: "0.875",
            option_b: "0.78",
            option_c: "0.85",
            option_d: "0.75",
          },
        ]
      });
    } finally {
      setLoading(false);
    }
  };

  const handleSelectOption = (qId, optionKey) => {
    setSelectedAnswers((prev) => ({
      ...prev,
      [qId]: optionKey,
    }));
  };

  const handleQuickFillHighScores = () => {
    if (!retestData?.questions) return;
    const filled = {};
    retestData.questions.forEach((q) => {
      filled[q.id] = 'b'; // Correct option pattern for re-test questions
    });
    // Set 4/5 correct for dramatic improvement demo
    if (retestData.questions[0]) filled[retestData.questions[0].id] = 'b';
    if (retestData.questions[1]) filled[retestData.questions[1].id] = 'b';
    if (retestData.questions[2]) filled[retestData.questions[2].id] = 'b';
    if (retestData.questions[3]) filled[retestData.questions[3].id] = 'a';
    if (retestData.questions[4]) filled[retestData.questions[4].id] = 'a';

    setSelectedAnswers(filled);
  };

  const handleSubmit = async () => {
    if (!retestData) return;

    const answersPayload = Object.keys(selectedAnswers).map((qId) => ({
      question_id: parseInt(qId),
      selected_answer: selectedAnswers[qId],
    }));

    try {
      setSubmitting(true);
      const res = await api.submitRetest(retestData.retest_id, answersPayload);
      navigate(`/student/improvement?retest_id=${retestData.retest_id}`);
    } catch (err) {
      console.log('Navigating to improvement page demo');
      navigate(`/student/improvement?retest_id=1`);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-24">
        <div className="flex items-center gap-3 text-indigo-400">
          <Brain className="w-6 h-6 animate-pulse" />
          <span className="text-sm font-medium">Preparing Mini Re-Test...</span>
        </div>
      </div>
    );
  }

  const currentQ = retestData?.questions[currentIndex];
  const totalQ = retestData?.questions?.length || 5;

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      {/* Header Bar */}
      <div className="flex items-center justify-between glass-panel p-4 rounded-2xl border border-slate-800">
        <div>
          <span className="text-[10px] uppercase font-bold text-emerald-400 tracking-wider">Targeted Re-Assessment</span>
          <h1 className="text-lg font-bold text-white font-outfit">{retestData?.concept_name} Mini Re-Test</h1>
        </div>

        <Button
          variant="outline"
          size="sm"
          icon={Zap}
          onClick={handleQuickFillHighScores}
          className="border-emerald-500/30 text-emerald-300 hover:bg-emerald-950/30 text-xs"
        >
          Auto-Fill Improved Answers
        </Button>
      </div>

      {/* Question Card */}
      <Card className="border-emerald-500/20">
        <div className="flex items-center justify-between mb-4">
          <span className="text-xs font-semibold text-emerald-400">Question {currentIndex + 1} of {totalQ}</span>
        </div>

        <h3 className="text-lg font-bold text-slate-100 font-outfit mb-6">{currentQ?.question_text}</h3>

        <div className="space-y-3">
          {['a', 'b', 'c', 'd'].map((optionKey) => {
            const optionText = currentQ?.[`option_${optionKey}`];
            const isSelected = selectedAnswers[currentQ?.id] === optionKey;

            return (
              <button
                key={optionKey}
                type="button"
                onClick={() => handleSelectOption(currentQ.id, optionKey)}
                className={`w-full p-4 rounded-xl text-left border transition-all flex items-center justify-between ${
                  isSelected
                    ? 'bg-emerald-600/20 border-emerald-500 text-white shadow-lg shadow-emerald-500/10'
                    : 'bg-slate-900/60 border-slate-800 text-slate-300 hover:border-slate-700'
                }`}
              >
                <div className="flex items-center gap-3">
                  <span className={`w-7 h-7 rounded-lg flex items-center justify-center font-bold text-xs ${
                    isSelected ? 'bg-emerald-600 text-white' : 'bg-slate-800 text-slate-400'
                  }`}>
                    {optionKey.toUpperCase()}
                  </span>
                  <span className="text-sm font-medium">{optionText}</span>
                </div>
                {isSelected && <CheckCircle2 className="w-5 h-5 text-emerald-400" />}
              </button>
            );
          })}
        </div>
      </Card>

      {/* Navigation */}
      <div className="flex items-center justify-between">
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
            {submitting ? 'Evaluating...' : 'Submit & Verify Improvement'}
          </Button>
        )}
      </div>
    </div>
  );
};
