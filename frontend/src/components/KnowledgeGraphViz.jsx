import React, { useState } from 'react';
import { Brain, ArrowRight, Info, CheckCircle2, AlertTriangle, HelpCircle, Flame } from 'lucide-react';

export const KnowledgeGraphViz = ({
  graphData,
  rootConceptName = "Fractions",
  weakConcepts = ["Ratio", "Percentage", "Profit & Loss"],
  onSelectNode,
}) => {
  const [selectedNode, setSelectedNode] = useState(null);

  // Pre-calculated horizontal hierarchy positions for standard 5 math concepts
  const conceptPositions = {
    "Numbers": { x: 100, y: 200 },
    "Fractions": { x: 300, y: 200 },
    "Ratio": { x: 500, y: 120 },
    "Percentage": { x: 500, y: 280 },
    "Profit & Loss": { x: 720, y: 200 },
  };

  const defaultNodes = [
    { id: 1, name: "Numbers", mastery: 90, status: "strong" },
    { id: 2, name: "Fractions", mastery: 40, status: "weak", is_root_cause: true },
    { id: 3, name: "Ratio", mastery: 45, status: "weak" },
    { id: 4, name: "Percentage", mastery: 35, status: "weak" },
    { id: 5, name: "Profit & Loss", mastery: 30, status: "weak" },
  ];

  const nodes = graphData?.nodes?.length ? graphData.nodes : defaultNodes;

  const edges = [
    { source: "Numbers", target: "Fractions" },
    { source: "Fractions", target: "Ratio" },
    { source: "Fractions", target: "Percentage" },
    { source: "Ratio", target: "Percentage" },
    { source: "Percentage", target: "Profit & Loss" },
    { source: "Fractions", target: "Profit & Loss" },
  ];

  const getNodeColor = (node) => {
    const isRoot = node.name === rootConceptName || node.is_root_cause;
    if (isRoot) return { bg: '#8b5cf6', stroke: '#c084fc', text: '#ffffff', glow: 'rgba(139, 92, 246, 0.6)' };
    
    if (node.mastery >= 75 || node.status === 'strong') {
      return { bg: '#10b981', stroke: '#34d399', text: '#ffffff', glow: 'rgba(16, 185, 129, 0.4)' };
    }
    if (node.mastery >= 50 || node.status === 'moderate') {
      return { bg: '#f59e0b', stroke: '#fbbf24', text: '#ffffff', glow: 'rgba(245, 158, 11, 0.4)' };
    }
    return { bg: '#ef4444', stroke: '#f87171', text: '#ffffff', glow: 'rgba(239, 68, 68, 0.4)' };
  };

  return (
    <div className="relative w-full glass-panel rounded-2xl p-6 border border-slate-800">
      {/* Legend */}
      <div className="flex flex-wrap items-center justify-between gap-4 mb-6 pb-4 border-b border-slate-800">
        <div className="flex items-center gap-2">
          <Brain className="w-5 h-5 text-indigo-400" />
          <h4 className="font-bold text-slate-100 text-sm">Concept Prerequisite Graph</h4>
        </div>
        <div className="flex flex-wrap items-center gap-4 text-xs font-medium">
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded-full bg-purple-500 ring-4 ring-purple-500/30 animate-pulse" />
            <span className="text-purple-300 font-bold">Probable Root Cause</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded-full bg-rose-500" />
            <span className="text-rose-400">Weak Gap</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded-full bg-amber-500" />
            <span className="text-amber-400">Moderate</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded-full bg-emerald-500" />
            <span className="text-emerald-400">Mastered</span>
          </div>
        </div>
      </div>

      {/* SVG Canvas */}
      <div className="relative overflow-x-auto">
        <svg viewBox="0 0 820 400" className="w-full h-80 min-w-[700px]">
          <defs>
            <marker
              id="arrowhead"
              markerWidth="10"
              markerHeight="7"
              refX="32"
              refY="3.5"
              orient="auto"
            >
              <polygon points="0 0, 10 3.5, 0 7" fill="#64748b" />
            </marker>
            <marker
              id="arrowhead-highlight"
              markerWidth="10"
              markerHeight="7"
              refX="32"
              refY="3.5"
              orient="auto"
            >
              <polygon points="0 0, 10 3.5, 0 7" fill="#c084fc" />
            </marker>
          </defs>

          {/* Render Edges */}
          {edges.map((edge, index) => {
            const start = conceptPositions[edge.source];
            const end = conceptPositions[edge.target];
            if (!start || !end) return null;

            const isRootEdge = edge.source === rootConceptName || edge.target === rootConceptName;

            return (
              <g key={index}>
                <line
                  x1={start.x}
                  y1={start.y}
                  x2={end.x}
                  y2={end.y}
                  stroke={isRootEdge ? "#a855f7" : "#334155"}
                  strokeWidth={isRootEdge ? "2.5" : "1.5"}
                  strokeDasharray={isRootEdge ? "none" : "4 4"}
                  markerEnd={isRootEdge ? "url(#arrowhead-highlight)" : "url(#arrowhead)"}
                  className="transition-all duration-300"
                />
              </g>
            );
          })}

          {/* Render Nodes */}
          {nodes.map((node) => {
            const pos = conceptPositions[node.name] || { x: 400, y: 200 };
            const isRoot = node.name === rootConceptName || node.is_root_cause;
            const colors = getNodeColor(node);

            return (
              <g
                key={node.id || node.name}
                transform={`translate(${pos.x}, ${pos.y})`}
                className="cursor-pointer group"
                onClick={() => {
                  setSelectedNode(node);
                  if (onSelectNode) onSelectNode(node);
                }}
              >
                {/* Outer Pulsing Aura for Root Cause */}
                {isRoot && (
                  <circle
                    r="40"
                    fill="none"
                    stroke="#a855f7"
                    strokeWidth="2.5"
                    opacity="0.7"
                    className="animate-ping"
                  />
                )}

                {/* Node Glow Shadow */}
                <circle
                  r="30"
                  fill={colors.bg}
                  opacity="0.2"
                  filter="blur(8px)"
                />

                {/* Main Node Circle */}
                <circle
                  r="28"
                  fill={colors.bg}
                  stroke={colors.stroke}
                  strokeWidth={isRoot ? "3" : "2"}
                  className="transition-transform duration-200 group-hover:scale-110 shadow-lg"
                />

                {/* Label inside Circle */}
                <text
                  textAnchor="middle"
                  dy="4"
                  fill="#ffffff"
                  fontSize="12"
                  fontWeight="bold"
                  className="pointer-events-none select-none font-sans"
                >
                  {node.mastery != null ? `${node.mastery}%` : node.name.substring(0, 3)}
                </text>

                {/* Concept Title Below Node */}
                <text
                  textAnchor="middle"
                  dy="46"
                  fill={isRoot ? "#c084fc" : "#e2e8f0"}
                  fontSize="13"
                  fontWeight={isRoot ? "bold" : "600"}
                  className="pointer-events-none select-none font-outfit"
                >
                  {node.name}
                </text>

                {/* Root Badge Label Above Node */}
                {isRoot && (
                  <g transform="translate(0, -38)">
                    <rect
                      x="-55"
                      y="-12"
                      width="110"
                      height="20"
                      rx="10"
                      fill="#7e22ce"
                      stroke="#c084fc"
                      strokeWidth="1"
                    />
                    <text
                      textAnchor="middle"
                      dy="2"
                      fill="#ffffff"
                      fontSize="9"
                      fontWeight="bold"
                      className="pointer-events-none select-none uppercase tracking-wider"
                    >
                      ROOT CAUSE
                    </text>
                  </g>
                )}
              </g>
            );
          })}
        </svg>
      </div>

      {/* Selected Node Details Bar */}
      {selectedNode && (
        <div className="mt-4 p-4 rounded-xl bg-slate-900 border border-slate-800 flex items-center justify-between text-xs animate-fadeIn">
          <div>
            <span className="font-bold text-slate-200 text-sm">{selectedNode.name}</span>
            <p className="text-slate-400 mt-0.5">
              {selectedNode.name === rootConceptName
                ? "Identified as the root gap triggering downstream errors in dependent concepts."
                : "Part of the Mathematics prerequisite learning chain."}
            </p>
          </div>
          <div className="flex items-center gap-2">
            <span className="px-2.5 py-1 rounded-md bg-slate-800 text-slate-300 font-medium">
              Mastery: {selectedNode.mastery}%
            </span>
          </div>
        </div>
      )}
    </div>
  );
};
