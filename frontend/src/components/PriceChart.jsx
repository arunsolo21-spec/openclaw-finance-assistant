import React, { useMemo } from 'react';
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';

const CustomTooltip = ({ active, payload, label }) => {
  if (active && payload && payload.length) {
    return (
      <div className="bg-void border border-border p-3 rounded-sm text-xs font-mono shadow-xl shadow-black/50">
        <p className="text-muted mb-1">{label}</p>
        <p className="text-primary font-medium">${payload[0].value.toFixed(2)}</p>
      </div>
    );
  }
  return null;
};

export default function PriceChart({ data }) {
  const chartData = useMemo(() => {
    if (data?.historical_prices && data.historical_prices.length > 0) {
      return data.historical_prices.map(item => ({
        date: new Date(item.date || item.Date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
        price: item.price || item.Close || 0
      }));
    }
    return [];
  }, [data]);

  if (chartData.length === 0) {
    return (
      <div className="h-full flex flex-col justify-center items-center text-muted">
        <h3 className="text-[10px] tracking-[0.3em] mb-2">PRICE CHART</h3>
        <p className="text-sm font-light">Market data unavailable</p>
      </div>
    );
  }

  const isPositive = chartData[chartData.length - 1].price >= chartData[0].price;
  // Use Red for down, a clean white/grey or subtle green for up to maintain the Red/Black theme strictly
  const strokeColor = isPositive ? '#22C55E' : '#EF4444';
  const fillColor = isPositive ? '#22C55E' : '#EF4444';

  return (
    <div className="h-full flex flex-col">
      <div className="flex justify-between items-start mb-4">
        <div>
          <h3 className="text-[10px] text-muted tracking-[0.3em]">PRICE CHART</h3>
          <p className="text-secondary text-xs mt-1 tracking-wide">{data?.ticker} · Historical</p>
        </div>
        <div className="text-right">
          <p className={`text-xl font-bold ${isPositive ? 'text-success' : 'text-danger'}`}>
            ${chartData[chartData.length - 1].price.toFixed(2)}
          </p>
        </div>
      </div>

      <div className="flex-1 min-h-0">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={chartData} margin={{ top: 5, right: 5, left: -20, bottom: 5 }}>
            <defs>
              <linearGradient id="colorPrice" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor={fillColor} stopOpacity={0.1}/>
                <stop offset="100%" stopColor={fillColor} stopOpacity={0} />
              </linearGradient>
            </defs>
            <XAxis 
              dataKey="date" 
              axisLine={false} 
              tickLine={false} 
              tick={{ fill: '#555555', fontSize: 10, fontFamily: 'JetBrains Mono' }} 
            />
            <YAxis 
              domain={['auto', 'auto']} 
              axisLine={false} 
              tickLine={false} 
              tick={{ fill: '#555555', fontSize: 10, fontFamily: 'JetBrains Mono' }} 
              tickFormatter={(val) => `$${val}`}
            />
            <Tooltip content={<CustomTooltip />} />
            <Area 
              type="monotone" 
              dataKey="price" 
              stroke={strokeColor} 
              strokeWidth={2} 
              fillOpacity={1} 
              fill="url(#colorPrice)" 
              dot={false}
              activeDot={{ r: 4, fill: strokeColor, stroke: '#000', strokeWidth: 2 }}
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}