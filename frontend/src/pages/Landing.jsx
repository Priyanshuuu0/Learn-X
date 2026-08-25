import React from 'react';
import { Link } from 'react-router-dom';
import {
  Brain,
  Search,
  GitBranch,
  BookOpen,
  RotateCcw,
  TrendingUp,
  ArrowRight,
  Sparkles,
  CheckCircle2,
  Users,
  ShieldCheck,
  Zap,
  BarChart2
} from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';

export const Landing = () => {
  const steps = [
    {
      title: "1. Assess",
      desc: "Student takes a diagnostic test in Mathematics.",
      icon: Search,
      color: "from-blue-500 to-indigo-500",
    },
    {
      title: "2. Detect",
      desc: "AI identifies recurring error patterns across topics.",
      icon: Zap,
      color: "from-indigo-500 to-purple-500",
    },
    {
      title: "3. Diagnose",
      desc: "Knowledge Graph traces the root prerequisite gap.",
      icon: GitBranch,
      color: "from-purple-500 to-pink-500",
    },
    {
      title: "4. Intervene",
      desc: "Targeted learning material & practice are recommended.",
      icon: BookOpen,
      color: "from-pink-500 to-rose-500",
    },
    {
      title: "5. Re-Test",
      desc: "Student takes a focused mini assessment.",
      icon: RotateCcw,
      color: "from-amber-500 to-emerald-500",
    },
    {
      title: "6. Verify",
      desc: "System compares Before vs After mastery to verify gains.",
      icon: TrendingUp,
      color: "from-emerald-500 to-teal-500",
    },
  ];

  const features = [
    {
      title: "AI Root-Cause Diagnosis Engine",
      desc: "Does not just report marks. Analyzes error frequency, prerequisite relationships, and difficulty signals to infer why mistakes happen.",
      icon: Brain,
    },
    {
      title: "Interactive Knowledge Graph",
      desc: "Visualizes relationships between concepts (Numbers → Fractions → Ratio → Percentage → Profit & Loss) and highlights gaps.",
      icon: GitBranch,
    },
    {
      title: "Personalized Recovery Loop",
      desc: "Delivers targeted concept tutorials and practice questions specifically tailored to repair the identified root prerequisite.",
      icon: BookOpen,
    },
    {
      title: "Teacher Class Analytics",
      desc: "Provides real-time concept heatmaps, identifies students needing attention, and displays class-wide root cause trends.",
      icon: BarChart2,
    },
  ];

  return (
    <div className="space-y-24 py-6">
      {/* Hero Section */}
      <section className="relative text-center space-y-8 max-w-4xl mx-auto pt-8">
        <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full glass-panel border border-indigo-500/30 text-indigo-300 text-xs font-semibold animate-float">
          <Sparkles className="w-4 h-4 text-purple-400" />
          <span>SIH Hackathon Ready — Mathematics Prototype</span>
        </div>

        <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight text-white font-outfit leading-tight">
          From Marks to the <br />
          <span className="gradient-text">Science Behind Learning</span>
        </h1>

        <p className="text-lg sm:text-xl text-slate-300 max-w-2xl mx-auto leading-relaxed">
          Traditional tests tell students <em>what</em> they got wrong.
          <strong className="text-indigo-300 font-semibold"> LEARN-X</strong> analyzes mistake patterns, traces the underlying prerequisite root cause, intervenes, and verifies improvement.
        </p>

        <div className="flex flex-wrap items-center justify-center gap-4 pt-4">
          <Link to="/login">
            <Button variant="gradient" size="lg" icon={Sparkles}>
              Try Live Demo
            </Button>
          </Link>
          <Link to="/login">
            <Button variant="outline" size="lg" icon={Users}>
              View Teacher Portal
            </Button>
          </Link>
        </div>

        {/* Demo Value Proposition */}
        <div className="p-4 rounded-2xl glass-panel border border-slate-800 text-slate-400 text-xs sm:text-sm max-w-xl mx-auto flex items-center justify-center gap-6">
          <div className="flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-emerald-400" />
            <span>Explainable AI Engine</span>
          </div>
          <div className="flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-emerald-400" />
            <span>Zero External API Costs</span>
          </div>
        </div>
      </section>

      {/* The 6-Step Closed Learning Loop */}
      <section className="space-y-10">
        <div className="text-center space-y-3 max-w-2xl mx-auto">
          <h2 className="text-3xl font-extrabold text-white font-outfit">
            The Complete Closed-Loop System
          </h2>
          <p className="text-slate-400 text-sm">
            Watch how LEARN-X transforms an incorrect answer into verified mastery.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {steps.map((step, idx) => {
            const Icon = step.icon;
            return (
              <Card key={idx} className="relative group hover:border-indigo-500/50">
                <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${step.color} flex items-center justify-center text-white mb-4 shadow-lg`}>
                  <Icon className="w-6 h-6" />
                </div>
                <h3 className="text-lg font-bold text-slate-100 font-outfit mb-2">{step.title}</h3>
                <p className="text-slate-400 text-sm leading-relaxed">{step.desc}</p>
              </Card>
            );
          })}
        </div>
      </section>

      {/* Mathematics Concept Progression Demo */}
      <section className="glass-panel rounded-3xl p-8 border border-slate-800 space-y-8">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 border-b border-slate-800 pb-6">
          <div>
            <span className="text-xs font-bold uppercase tracking-wider text-indigo-400">Targeted Demonstration Scenario</span>
            <h2 className="text-2xl font-bold text-white font-outfit mt-1">
              Mathematics Prerequisite Graph
            </h2>
          </div>
          <div className="text-xs text-slate-400 max-w-md">
            Example: Rahul scores poorly in Ratio, Percentage, and Profit & Loss.
            LEARN-X identifies <strong>Fractions</strong> as the underlying root cause.
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-5 gap-4 text-center">
          {[
            { name: "Numbers", desc: "Foundational Arithmetic" },
            { name: "Fractions", desc: "Root Gap Identified", highlight: true },
            { name: "Ratio", desc: "Proportional Errors" },
            { name: "Percentage", desc: "Conversion Failure" },
            { name: "Profit & Loss", desc: "Applied Struggle" },
          ].map((item, i) => (
            <div
              key={i}
              className={`p-4 rounded-xl border transition-all ${
                item.highlight
                  ? "bg-purple-950/40 border-purple-500/50 shadow-lg shadow-purple-500/20 text-purple-200"
                  : "bg-slate-900/60 border-slate-800 text-slate-300"
              }`}
            >
              <div className="text-xs font-bold text-slate-500 mb-1">Step {i + 1}</div>
              <div className="font-bold font-outfit text-base text-slate-100">{item.name}</div>
              <div className="text-[11px] text-slate-400 mt-1">{item.desc}</div>
            </div>
          ))}
        </div>
      </section>

      {/* Core Features Grid */}
      <section className="space-y-10">
        <div className="text-center space-y-3">
          <h2 className="text-3xl font-extrabold text-white font-outfit">
            Designed for SIH Hackathon Excellence
          </h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {features.map((f, i) => {
            const Icon = f.icon;
            return (
              <div key={i} className="glass-panel p-6 rounded-2xl border border-slate-800 flex gap-4">
                <div className="w-12 h-12 rounded-xl bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400 flex-shrink-0">
                  <Icon className="w-6 h-6" />
                </div>
                <div>
                  <h3 className="text-lg font-bold text-slate-100 font-outfit mb-1">{f.title}</h3>
                  <p className="text-slate-400 text-sm leading-relaxed">{f.desc}</p>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* Call to Action */}
      <section className="text-center glass-panel p-12 rounded-3xl border border-indigo-500/30 bg-gradient-to-b from-indigo-950/20 to-slate-950 space-y-6">
        <h2 className="text-3xl font-extrabold text-white font-outfit">
          Ready to Experience the AI Learning Loop?
        </h2>
        <p className="text-slate-300 max-w-xl mx-auto text-sm">
          Log in with pre-seeded demo student accounts or launch the teacher dashboard to view real-time class heatmaps.
        </p>
        <Link to="/login" className="inline-block">
          <Button variant="gradient" size="lg" icon={Sparkles}>
            Launch Demo Portal
          </Button>
        </Link>
      </section>
    </div>
  );
};
