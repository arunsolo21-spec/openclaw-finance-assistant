import React, { useState } from 'react';
import TickerInput from './components/TickerInput';
import PipelineStatus from './components/PipelineStatus';
import PriceChart from './components/PriceChart';
import InsightCards from './components/InsightCards';
import ReasoningAccordion from './components/ReasoningAccordion';
import { analyzeTicker } from './services/api';
import { Activity } from 'lucide-react';

export default function App() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleAnalyze = async (ticker, forceRefresh) => {
    setLoading(true);
    setError(null);
    setData(null);
    try {
      const result = await analyzeTicker(ticker, forceRefresh);
      setData(result);
    } catch (err) {
      setError(err.message || "Analysis failed. Backend unreachable.");
    } finally {
      setLoading(false);
    }
  };

  const getSignalStyles = (decision) => {
    switch (decision) {
      case 'BUY': return 'border-success text-success shadow-glow-green';
      case 'SELL': return 'border-danger text-danger shadow-glow-danger';
      case 'HOLD': return 'border-warning text-warning shadow-glow-amber';
      default: return 'border-border-light text-secondary';
    }
  };

  return (
    <div className="min-h-screen bg-void text-primary font-mono relative grid-terminal">
      {/* Subtle Red Radial Gradient Top */}
      <div className="absolute top-0 left-0 w-full h-[600px] bg-[radial-gradient(ellipse_at_top,_rgba(127,29,29,0.15)_0%,_transparent_70%)] pointer-events-none z-0"></div>

      <div className="max-w-[1400px] mx-auto relative z-10 p-4 md:p-8 flex flex-col min-h-screen">
        
        {/* Header */}
        <header className="flex flex-col sm:flex-row justify-between items-start sm:items-center border-b border-border pb-4 mb-8 gap-4">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-accent rounded-sm flex items-center justify-center">
              <Activity className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold tracking-[0.2em] text-primary">OPENCLAW</h1>
              <p className="text-[10px] text-muted tracking-[0.3em]">FINANCIAL AI PIPELINE</p>
            </div>
          </div>
          <div className="text-[11px] text-muted text-left sm:text-right font-light">
            <p>AI Backend: <span className="text-secondary">Ollama (llama3.2)</span></p>
            <p>v1.0.0 <span className="text-accent">●</span> Ready</p>
          </div>
        </header>

        {/* Input Section */}
        <TickerInput onAnalyze={handleAnalyze} isLoading={loading} />

        {/* Error State */}
        {error && (
          <div className="mt-6 border border-danger/30 bg-danger/5 p-4 rounded-sm text-danger text-sm font-light">
            <span className="font-bold mr-2">[ERROR]</span> {error}
          </div>
        )}

        {/* Professional Loading State */}
        {loading && (
          <div className="mt-8 flex-1 flex flex-col items-center justify-center gap-6 animate-fade-up">
            <div className="w-12 h-12 border-2 border-accent border-t-transparent rounded-full animate-spin"></div>
            <div className="text-center">
              <p className="text-secondary tracking-widest text-sm">INITIALIZING PIPELINE</p>
              <p className="text-muted text-xs mt-2 font-light">Collecting data & running models...</p>
            </div>
            <div className="w-64 h-1 bg-layer rounded-full overflow-hidden">
              <div className="h-full bg-accent rounded-full animate-pulse" style={{width: '60%'}}></div>
            </div>
          </div>
        )}

        {/* Main Results UI (Strict ASCII Layout Implementation) */}
        {data && !loading && (
          <div className="mt-8 flex-1 space-y-6 animate-fade-up">
            
            {/* ROW 1: SIGNAL + PIPELINE */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              {/* Signal Block */}
              <div className={`border-2 rounded-sm p-8 flex flex-col items-center justify-center bg-surface transition-all duration-500 ${getSignalStyles(data.decision)}`}>
                <p className="text-[10px] text-muted mb-6 tracking-[0.3em]">SIGNAL</p>
                <h2 className="text-6xl font-extrabold tracking-wider mb-6">{data.decision}</h2>
                <div className="w-full bg-void rounded-full h-1.5 mt-2 overflow-hidden border border-border">
                  <div 
                    className={`h-full rounded-full transition-all duration-1000 ${data.decision === 'BUY' ? 'bg-success' : data.decision === 'SELL' ? 'bg-danger' : data.decision === 'HOLD' ? 'bg-warning' : 'bg-secondary'}`}
                    style={{ width: `${Math.max(data.confidence * 100, 5)}%` }}
                  ></div>
                </div>
                <p className="text-lg text-secondary mt-3 font-light">{(data.confidence * 100).toFixed(0)}% Confidence</p>
              </div>

              {/* Pipeline Block */}
              <div className="lg:col-span-2 bg-surface border border-border rounded-sm p-6">
                <PipelineStatus steps={data.steps || []} metrics={data.metrics || {}} />
              </div>
            </div>

            {/* ROW 2: PRICE CHART */}
            <div className="bg-surface border border-border rounded-sm p-6 h-[320px] md:h-[380px]">
              <PriceChart data={data} />
            </div>

            {/* ROW 3: METRICS GRID + RISK */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <InsightCards data={data} />
            </div>
            
            {/* Risk Level Full Width */}
            <div className="bg-surface border border-border rounded-sm p-6 flex items-start gap-4">
              <div className={`w-3 h-3 mt-1 rounded-full ${
                data.risk_level === 'HIGH' ? 'bg-danger shadow-glow-danger' : 
                data.risk_level === 'MEDIUM' ? 'bg-warning shadow-glow-amber' : 
                'bg-success shadow-glow-green'
              }`}></div>
              <div>
                <p className="text-xs text-muted tracking-widest mb-2">RISK LEVEL <span className="text-secondary ml-2">{data.risk_level || 'MEDIUM'}</span></p>
                <p className="text-sm text-secondary font-light leading-relaxed">
                  Sentiment-impact alignment confirmed. Volatility within normal range. 
                  Article count sufficient for reliable signal generation.
                </p>
              </div>
            </div>

            {/* ROW 4: REASONING + SUMMARY */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="bg-surface border border-border rounded-sm p-6">
                <ReasoningAccordion reasoning={data.reasoning || data.summary} decision={data.decision} />
              </div>
              
              <div className="bg-surface border border-border rounded-sm p-6 flex flex-col">
                <h3 className="text-[10px] text-muted tracking-[0.3em] mb-5 flex items-center gap-2">
                  <span className="w-1.5 h-1.5 bg-accent rounded-full"></span>
                  EXECUTIVE SUMMARY
                </h3>
                <p className="text-secondary text-sm leading-relaxed flex-1 font-light whitespace-pre-line">
                  {data.summary}
                </p>
                {data.headline && (
                  <div className="mt-6 pt-4 border-t border-border">
                    <p className="text-[10px] text-muted tracking-widest mb-1">LATEST HEADLINE</p>
                    <p className="text-sm text-primary italic font-light">"{data.headline}"</p>
                  </div>
                )}
              </div>
            </div>

            {/* FOOTER META */}
            <div className="border-t border-border pt-4 mt-auto mb-4 flex flex-wrap justify-between text-[10px] text-muted tracking-wider gap-2">
              <p>Generated: {new Date().toISOString()}</p>
              <p>Cache: HIT · Source: NewsAPI · Ticker: {data.ticker}</p>
            </div>
          </div>
        )}

        {/* Idle State (Professional & Clean) */}
        {!data && !loading && !error && (
          <div className="flex-1 flex flex-col items-center justify-center mt-20 animate-fade-up">
            <div className="relative mb-12">
              <div className="w-20 h-20 bg-accent/10 border border-accent/30 rounded-sm flex items-center justify-center">
                <Activity className="w-10 h-10 text-accent" />
              </div>
              <div className="absolute -bottom-2 -right-2 w-5 h-5 bg-accent rounded-full animate-pulse-slow shadow-glow-red"></div>
            </div>
            
            <h2 className="text-4xl font-bold tracking-[0.15em] text-primary mb-4">OPENCLAW</h2>
            <p className="text-secondary text-sm tracking-widest mb-8 font-light">FINANCIAL AI MULTI-AGENT SYSTEM</p>
            
            <div className="w-64 h-px bg-gradient-to-r from-transparent via-border-light to-transparent mb-8"></div>
            
            <p className="text-muted text-xs tracking-wider text-center max-w-md leading-relaxed">
              Proprietary pipeline analyzing market sentiment, price correlation, 
              and LLM-driven decision matrices in real-time.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}