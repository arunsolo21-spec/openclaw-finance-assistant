import React, { useState, useEffect } from 'react';
import { Check, X, Loader2, Circle } from 'lucide-react';

const StepIcon = ({ status }) => {
  const styles = {
    completed: 'text-success',
    failed: 'text-danger',
    running: 'text-accent',
    pending: 'text-muted/30'
  };
  switch (status) {
    case 'completed': return <Check className={`w-4 h-4 ${styles[status]}`} />;
    case 'failed': return <X className={`w-4 h-4 ${styles[status]}`} />;
    case 'running': return <Loader2 className={`w-4 h-4 ${styles[status]} animate-spin`} />;
    default: return <Circle className={`w-3 h-3 ${styles[status]}`} />;
  }
};

export default function PipelineStatus({ steps, metrics }) {
  const [visibleSteps, setVisibleSteps] = useState([]);

  useEffect(() => {
    setVisibleSteps([]);
    if (steps.length > 0) {
      steps.forEach((_, index) => {
        setTimeout(() => {
          setVisibleSteps(prev => [...prev, _]);
        }, index * 120);
      });
    }
  }, [steps]);

  return (
    <div className="h-full flex flex-col">
      <h3 className="text-[10px] text-muted tracking-[0.3em] mb-6 flex items-center gap-2">
        <span className="w-1.5 h-1.5 bg-success rounded-full"></span>
        PIPELINE EXECUTION
      </h3>
      
      <div className="space-y-0 flex-1 border-l border-border ml-2 pl-6">
        {visibleSteps.map((step, index) => (
          <div 
            key={`${step.step_id}-${index}`}
            className="relative py-3 group animate-fade-up"
            style={{ animationDuration: '0.3s' }}
          >
            <div className={`absolute -left-[29px] top-1/2 -translate-y-1/2 w-2 h-2 rounded-full border border-border bg-void group-hover:border-secondary transition-colors
              ${step.status === 'completed' ? 'bg-success !border-success' : ''} 
              ${step.status === 'failed' ? 'bg-danger !border-danger' : ''}
            `}></div>
            
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <StepIcon status={step.status} />
                <span className="text-sm text-secondary tracking-wide">{step.name}</span>
              </div>
              <div className="text-[11px] text-muted font-light font-mono">
                {step.status === 'completed' || step.status === 'failed' 
                  ? `${(step.duration_ms / 1000).toFixed(2)}s` 
                  : step.status === 'running' ? 'processing...' : 'pending'}
              </div>
            </div>
          </div>
        ))}
      </div>

      {metrics.total_duration_ms && (
        <div className="mt-6 pt-4 border-t border-border flex justify-between text-[11px] text-muted tracking-wider">
          <span>TOTAL EXECUTION</span>
          <span className="text-primary font-medium">{(metrics.total_duration_ms / 1000).toFixed(2)}s</span>
        </div>
      )}
    </div>
  );
}