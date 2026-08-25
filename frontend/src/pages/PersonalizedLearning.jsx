import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { api } from '../services/api';
import { BookOpen, CheckCircle2, XCircle, RotateCcw, Sparkles, HelpCircle, ArrowRight, Lightbulb, Brain } from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';

export const PersonalizedLearning = () => {
  const navigate = useNavigate();
  const [recommendation, setRecommendation] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const [activeTab, setActiveTab] = useState('explanation'); // explanation | examples | practice
  const [showSolution, setShowSolution] = useState({});
  const [practiceAnswers, setPracticeAnswers] = useState({});
  const [practiceFeedback, setPracticeFeedback] = useState({});

  useEffect(() => {
    fetchRecommendation();
  }, []);

  const fetchRecommendation = async () => {
    try {
      setLoading(true);
      setError('');
      const data = await api.getMyLatestRecommendation();
      setRecommendation(data);
    } catch (err) {
      console.log('Using default Fractions tutorial');
      // Fallback default recommendation for Fractions
      setRecommendation({
        intervention_id: 1,
        concept_name: "Fractions",
        recommendation: "Focus on fractional operations and conversions to repair root learning gap.",
        learning_content: {
          title: "Mastering Fractions — The Core Building Block",
          explanation: "Fractions represent parts of a whole. Understanding fractions is CRUCIAL because ratios are fractional comparisons, percentages are fractions of 100, and profit/loss calculations rely on fractional change.",
          examples: [
            {
              title: "Example 1: Adding Fractions",
              problem: "Calculate: 2/3 + 1/4",
              solution: "LCM of 3 and 4 is 12. Convert: 8/12 + 3/12 = 11/12."
            },
            {
              title: "Example 2: Fraction to Percentage",
              problem: "Convert 3/5 to a percentage",
              solution: "3/5 × 100 = 60%. This connects fractions directly to percentages!"
            }
          ],
          key_points: [
            "Always simplify fractions to lowest terms using GCD.",
            "Find LCM when adding/subtracting fractions with different denominators.",
            "To divide fractions, multiply by the reciprocal (flip and multiply).",
            "Fractions, decimals, and percentages express the exact same proportional value."
          ]
        },
        practice_questions: [
          {
            id: 101,
            question_text: "What is 3/4 + 2/5?",
            option_a: "5/9",
            option_b: "23/20",
            option_c: "11/20",
            option_d: "6/20",
            correct_answer: "b",
            explanation: "LCM of 4 and 5 is 20. 15/20 + 8/20 = 23/20."
          },
          {
            id: 102,
            question_text: "Convert 7/8 into a decimal.",
            option_a: "0.875",
            option_b: "0.78",
            option_c: "0.85",
            option_d: "0.75",
            correct_answer: "a",
            explanation: "7 divided by 8 equals 0.875."
          }
        ]
      });
    } finally {
      setLoading(false);
    }
  };

  const handlePracticeSelect = (qId, optionKey, correctAnswer) => {
    setPracticeAnswers((prev) => ({ ...prev, [qId]: optionKey }));
    const isCorrect = optionKey.toLowerCase() === correctAnswer.toLowerCase();
    setPracticeFeedback((prev) => ({ ...prev, [qId]: isCorrect }));
  };

  const toggleSolution = (idx) => {
    setShowSolution((prev) => ({ ...prev, [idx]: !prev[idx] }));
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-24">
        <div className="flex items-center gap-3 text-indigo-400">
          <Brain className="w-6 h-6 animate-pulse" />
          <span className="text-sm font-medium">Loading Personalized Recovery Module...</span>
        </div>
      </div>
    );
  }

  const content = recommendation?.learning_content;
  const questions = recommendation?.practice_questions || [];

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      {/* Top Banner */}
      <div className="glass-panel p-6 rounded-3xl border border-indigo-500/30 bg-gradient-to-r from-indigo-950/40 via-purple-950/30 to-slate-900 flex flex-col sm:flex-row sm:items-center justify-between gap-6">
        <div>
          <span className="text-xs font-bold uppercase tracking-wider text-indigo-400 flex items-center gap-1.5">
            <Sparkles className="w-4 h-4" />
            Targeted Recovery Module
          </span>
          <h1 className="text-2xl font-extrabold text-white font-outfit mt-1">
            {recommendation?.concept_name || 'Fractions'} Mastery
          </h1>
          <p className="text-slate-300 text-xs mt-1">
            Repairing the identified root prerequisite gap
          </p>
        </div>

        <Link to={`/student/retest?diagnosis_id=${recommendation?.diagnosis_id || 1}`}>
          <Button variant="gradient" size="lg" icon={RotateCcw}>
            Take Mini Re-Test
          </Button>
        </Link>
      </div>

      {/* Tabs Header */}
      <div className="flex items-center gap-2 border-b border-slate-800 pb-2">
        <button
          type="button"
          onClick={() => setActiveTab('explanation')}
          className={`px-4 py-2 rounded-xl text-xs font-bold transition-all flex items-center gap-2 ${
            activeTab === 'explanation'
              ? 'bg-indigo-600 text-white shadow-lg shadow-indigo-600/20'
              : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'
          }`}
        >
          <BookOpen className="w-4 h-4" />
          Core Explanation
        </button>

        <button
          type="button"
          onClick={() => setActiveTab('examples')}
          className={`px-4 py-2 rounded-xl text-xs font-bold transition-all flex items-center gap-2 ${
            activeTab === 'examples'
              ? 'bg-indigo-600 text-white shadow-lg shadow-indigo-600/20'
              : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'
          }`}
        >
          <Lightbulb className="w-4 h-4" />
          Worked Examples
        </button>

        <button
          type="button"
          onClick={() => setActiveTab('practice')}
          className={`px-4 py-2 rounded-xl text-xs font-bold transition-all flex items-center gap-2 ${
            activeTab === 'practice'
              ? 'bg-indigo-600 text-white shadow-lg shadow-indigo-600/20'
              : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'
          }`}
        >
          <CheckCircle2 className="w-4 h-4" />
          Practice Questions ({questions.length})
        </button>
      </div>

      {/* Tab 1: Core Explanation */}
      {activeTab === 'explanation' && (
        <div className="space-y-6">
          <Card title={content?.title || "Concept Tutorial"}>
            <p className="text-sm text-slate-200 leading-relaxed whitespace-pre-line bg-slate-900/80 p-4 rounded-xl border border-slate-800">
              {content?.explanation}
            </p>
          </Card>

          {content?.key_points && (
            <Card title="Key Takeaway Principles">
              <div className="space-y-2">
                {content.key_points.map((pt, i) => (
                  <div key={i} className="flex items-start gap-3 text-xs text-slate-300">
                    <CheckCircle2 className="w-4 h-4 text-emerald-400 flex-shrink-0 mt-0.5" />
                    <span>{pt}</span>
                  </div>
                ))}
              </div>
            </Card>
          )}
        </div>
      )}

      {/* Tab 2: Worked Examples */}
      {activeTab === 'examples' && (
        <div className="space-y-4">
          {content?.examples?.map((ex, idx) => (
            <Card key={idx} title={ex.title}>
              <div className="space-y-3">
                <div className="text-sm font-semibold text-slate-100 bg-slate-900 p-3 rounded-xl border border-slate-800">
                  Problem: {ex.problem}
                </div>

                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => toggleSolution(idx)}
                >
                  {showSolution[idx] ? 'Hide Solution' : 'View Step-by-Step Solution'}
                </Button>

                {showSolution[idx] && (
                  <div className="p-4 rounded-xl bg-emerald-950/20 border border-emerald-500/30 text-emerald-300 text-xs leading-relaxed animate-fadeIn">
                    <strong>Solution:</strong> {ex.solution}
                  </div>
                )}
              </div>
            </Card>
          ))}
        </div>
      )}

      {/* Tab 3: Practice Questions */}
      {activeTab === 'practice' && (
        <div className="space-y-6">
          {questions.map((q, idx) => {
            const selected = practiceAnswers[q.id];
            const isCorrect = practiceFeedback[q.id];

            return (
              <Card key={q.id || idx} title={`Practice Q${idx + 1}`}>
                <p className="text-sm font-bold text-slate-100 mb-4">{q.question_text}</p>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mb-4">
                  {['a', 'b', 'c', 'd'].map((key) => {
                    const optionText = q[`option_${key}`];
                    const isOptionSelected = selected === key;

                    return (
                      <button
                        key={key}
                        type="button"
                        onClick={() => handlePracticeSelect(q.id, key, q.correct_answer || 'b')}
                        className={`p-3 rounded-xl text-left border text-xs font-medium transition-all ${
                          isOptionSelected
                            ? isCorrect
                              ? 'bg-emerald-600/20 border-emerald-500 text-emerald-200'
                              : 'bg-rose-600/20 border-rose-500 text-rose-200'
                            : 'bg-slate-900 border-slate-800 text-slate-300 hover:border-slate-700'
                        }`}
                      >
                        <span className="font-bold mr-2 uppercase">{key}.</span> {optionText}
                      </button>
                    );
                  })}
                </div>

                {selected && (
                  <div className={`p-3 rounded-xl text-xs ${
                    isCorrect
                      ? 'bg-emerald-500/10 border border-emerald-500/30 text-emerald-300'
                      : 'bg-rose-500/10 border border-rose-500/30 text-rose-300'
                  }`}>
                    {isCorrect ? (
                      <span className="font-bold flex items-center gap-1.5">
                        <CheckCircle2 className="w-4 h-4" /> Correct! Great job applying fractional reasoning.
                      </span>
                    ) : (
                      <span>
                        <strong className="flex items-center gap-1.5 mb-1"><XCircle className="w-4 h-4" /> Incorrect.</strong>
                        {q.explanation || 'Remember to find a common denominator or simplify terms first.'}
                      </span>
                    )}
                  </div>
                )}
              </Card>
            );
          })}
        </div>
      )}

      {/* Bottom Re-Test Callout */}
      <div className="p-6 rounded-3xl glass-panel border border-emerald-500/30 text-center space-y-4 bg-gradient-to-r from-emerald-950/20 via-indigo-950/20 to-slate-900">
        <h3 className="text-xl font-bold text-white font-outfit">Ready to Prove Your Improvement?</h3>
        <p className="text-xs text-slate-300 max-w-md mx-auto">
          Take a short 5-question mini re-test to verify whether your root-cause gap in <strong>{recommendation?.concept_name || 'Fractions'}</strong> has been repaired.
        </p>
        <Link to={`/student/retest?diagnosis_id=${recommendation?.diagnosis_id || 1}`}>
          <Button variant="gradient" size="lg" icon={RotateCcw}>
            Launch Mini Re-Test
          </Button>
        </Link>
      </div>
    </div>
  );
};
