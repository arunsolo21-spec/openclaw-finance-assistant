import React, { useState } from 'react';
import { ChevronDown, GitBranch } from 'lucide-react';

export default function ReasoningAccordion({ reasoning, decision }) {
  const [isOpen, setIsOpen] = useState(true);

  const formatReasoning = (text) => {
    if (!text) return [];
    // Break into sentences, filter empty
    return text.split(/(?<=[.!?])\s+/).filter(s => s.length > 5);
  };

  const lines = formatReasoning(reasoning);

  return (
    <div>
      <button 
        onClick={() => setIsOpen(!isOpen)}
        className="w-full flex items-center justify-between text-[10px] text-muted tracking-[0.3em] mb-6 group"
      >
        <div className="flex items-center gap-2">
          <span className="w-1.5 h-1.5 bg-accent rounded-full"></span>
          DECISION REASONING
        </div>
        <ChevronDown className={`w-4 h-4 transition-transform text-secondary ${isOpen ? 'rotate-180' : ''}`} />
      </button>

      {isOpen && (
        <div className="bg-void border border-border rounded-sm p-5 text-sm font-mono animate-fade-up">
          <div className="flex items-start gap-2 text-accent mb-5">
            <GitBranch className="w-4 h-4 mt-0.5 flex-shrink-0" />
            <span className="text-xs tracking-wider">SIGNAL GENERATION LOGIC</span>
          </div>
          
          <div className="space-y-2 text-secondary font-light">
            {lines.map((line, i) => {
              const isLast = i === lines.length - 1;
              const prefix = isLast ? '└─' : '├─';
              const indent = isLast ? '  ' : '│  ';
              
              return (
                <div key={i} className="flex items-start">
                  <span className="text-muted select-none mr-2 font-normal whitespace-pre">{prefix}</span>
                  <span className="leading-relaxed">{line}</span>
                </div>
              );
            })}
          </div>

          <div className="mt-6 pt-4 border-t border-border flex items-center justify-between text-xs">
            <span className="text-muted tracking-wider">FINAL VERDICT</span>
            <span className={`font-bold tracking-widest ${
              decision === 'BUY' ? 'text-success' : 
              decision === 'SELL' ? 'text-danger' : 
              decision === 'HOLD' ? 'text-warning' : 'text-secondary'
            }`}>
              {decision}
            </span>
          </div>
        </div>
      )}
    </div>
  );
}