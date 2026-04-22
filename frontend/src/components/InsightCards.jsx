import React from 'react';
import { TrendingUp, TrendingDown, Minus, AlertTriangle, BarChart3, Activity } from 'lucide-react';

const Card = ({ title, value, subValue, icon: Icon, color, bgColor }) => (
  <div className="bg-surface border border-border rounded-sm p-5 hover:border-border-light transition-all duration-300 group h-full flex flex-col">
    <div className="flex items-center justify-between mb-6">
      <p className="text-[10px] text-muted tracking-[0.3em]">{title}</p>
      <div className={`p-2 rounded-sm ${bgColor}`}>
        <Icon className={`w-4 h-4 ${color}`} />
      </div>
    </div>
    <p className={`text-3xl font-bold tracking-wide mb-3 ${color}`}>{value}</p>
    {subValue && <p className="text-[11px] text-muted font-light leading-relaxed flex-1">{subValue}</p>}
  </div>
);

export default function InsightCards({ data }) {
  const score = data.sentiment_score || 0;
  const label = data.sentiment_label || 'neutral';
  
  const sentimentConfig = {
    positive: { color: 'text-success', bg: 'bg-success/10', icon: TrendingUp, sign: '+' },
    negative: { color: 'text-danger', bg: 'bg-danger/10', icon: TrendingDown, sign: '' },
    neutral: { color: 'text-warning', bg: 'bg-warning/10', icon: Minus, sign: '+' },
  }[label] || { color: 'text-secondary', bg: 'bg-layer', icon: Minus, sign: '' };

  const impactColor = data.impact_level === 'high' ? 'text-danger' : data.impact_level === 'medium' ? 'text-warning' : 'text-secondary';
  const impactBg = data.impact_level === 'high' ? 'bg-danger/10' : data.impact_level === 'medium' ? 'bg-warning/10' : 'bg-layer';

  const SentimentIcon = sentimentConfig.icon;

  return (
    <>
      <Card 
        title="SENTIMENT"
        value={`${sentimentConfig.sign}${score.toFixed(3)}`}
        subValue={`${label} · ${data.metrics?.news_fetched || 0} articles processed`}
        icon={SentimentIcon}
        color={sentimentConfig.color}
        bgColor={sentimentConfig.bg}
      />
      
      <Card 
        title="IMPACT LEVEL"
        value={data.impact_level?.toUpperCase()}
        subValue={`Correlation: ${data.price_movement_correlation?.toFixed(3) || 'N/A'} · Vol Adj: ${data.volatility_adjusted_score?.toFixed(3) || 'N/A'}`}
        icon={Activity}
        color={impactColor}
        bgColor={impactBg}
      />
      
      <Card 
        title="CONFIDENCE"
        value={`${(data.confidence * 100).toFixed(0)}%`}
        subValue="Based on multi-agent pipeline consensus"
        icon={BarChart3}
        color="text-accent"
        bgColor="bg-accent/10"
      />
    </>
  );
}