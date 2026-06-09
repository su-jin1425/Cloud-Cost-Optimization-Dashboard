import React from 'react';

interface StatCardProps {
  title: string;
  value: string;
  subtitle?: string;
  icon: React.ReactNode;
  trend?: 'up' | 'down' | 'neutral';
  trendValue?: string;
}

export function StatCard({
  title,
  value,
  subtitle,
  icon,
  trend,
  trendValue,
}: StatCardProps) {
  const trendColor =
    trend === 'up'
      ? 'text-rose-500'
      : trend === 'down'
      ? 'text-emerald-500'
      : 'text-slate-400';

  const trendArrow = trend === 'up' ? '+' : trend === 'down' ? '-' : '';

  return (
    <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6 flex items-start justify-between">
      <div className="flex-1 min-w-0">
        <p className="text-sm font-medium text-slate-500 truncate">{title}</p>
        <p className="mt-1 text-2xl font-bold text-slate-900 tracking-tight">
          {value}
        </p>
        {trendValue && (
          <p className={`mt-1 text-sm font-medium ${trendColor}`}>
            {trendArrow}
            {trendValue}
          </p>
        )}
        {subtitle && (
          <p className="mt-1 text-xs text-slate-400">{subtitle}</p>
        )}
      </div>
      <div className="ml-4 flex-shrink-0 p-3 bg-slate-50 rounded-lg">
        {icon}
      </div>
    </div>
  );
}
