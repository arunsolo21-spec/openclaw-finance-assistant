import React, { useState } from 'react';
import { Search, Loader2, RefreshCw, ArrowRight } from 'lucide-react';

export default function TickerInput({ onAnalyze, isLoading }) {
  const [ticker, setTicker] = useState('');
  const [forceRefresh, setForceRefresh] = useState(false);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (ticker.trim() && !isLoading) {
      onAnalyze(ticker.trim(), forceRefresh);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="bg-surface border border-border rounded-sm p-4 md:p-5 shadow-lg shadow-black/50">
      <div className="flex flex-col sm:flex-row gap-4 items-stretch sm:items-center">
        <div className="relative flex-1 group">
          <div className="absolute inset-y-0 left-0 flex items-center pl-4 pointer-events-none">
            <Search className="w-4 h-4 text-muted group-focus-within:text-accent transition-colors" />
          </div>
          <input
            type="text"
            value={ticker}
            onChange={(e) => setTicker(e.target.value.toUpperCase())}
            placeholder="Enter ticker symbol"
            disabled={isLoading}
            className="w-full bg-void border border-border rounded-sm pl-11 pr-4 py-3.5 text-primary placeholder-muted/50 focus:outline-none focus:border-accent/50 focus:ring-1 focus:ring-accent/20 transition-all disabled:opacity-40 font-mono tracking-[0.15em] text-sm"
            autoFocus
            spellCheck="false"
          />
        </div>
        
        <div className="flex gap-3 items-center">
          <label className="hidden sm:flex items-center gap-2 text-[11px] text-muted cursor-pointer select-none px-2 hover:text-secondary transition-colors">
            <input
              type="checkbox"
              checked={forceRefresh}
              onChange={(e) => setForceRefresh(e.target.checked)}
              className="w-3.5 h-3.5 rounded-sm bg-void border-border text-accent focus:ring-accent focus:ring-offset-0 cursor-pointer"
            />
            <RefreshCw className="w-3 h-3" />
            FORCE
          </label>

          <button
            type="submit"
            disabled={!ticker.trim() || isLoading}
            className="bg-accent hover:bg-red-700 active:bg-red-800 text-white font-semibold px-8 py-3.5 rounded-sm transition-all flex items-center justify-center gap-2 disabled:opacity-20 disabled:cursor-not-allowed shadow-glow-red group"
          >
            {isLoading ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <>
                <span className="tracking-[0.2em] text-xs font-bold">ANALYZE</span>
                <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
              </>
            )}
          </button>
        </div>
      </div>
    </form>
  );
}