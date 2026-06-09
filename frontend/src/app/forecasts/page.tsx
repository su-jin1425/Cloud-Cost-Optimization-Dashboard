'use client';

import React, { useEffect, useState } from 'react';
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from 'recharts';
import { TrendingUp, Target } from 'lucide-react';
import { getMonthlyForecasts, getForecastTrends, getBudgetSummary } from '@/services/forecasts';
import { CostForecast, ForecastTrends, BudgetSummary } from '@/types';
import { LoadingSkeleton } from '@/components/ui/LoadingSkeleton';
import { StatCard } from '@/components/ui/StatCard';
import { AppLayout } from '@/components/layout/AppLayout';

export default function ForecastsPage() {
  const [forecasts, setForecasts] = useState<CostForecast[]>([]);
  const [trends, setTrends] = useState<ForecastTrends | null>(null);
  const [budget, setBudget] = useState<BudgetSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const [f, t, b] = await Promise.all([
          getMonthlyForecasts(),
          getForecastTrends(),
          getBudgetSummary(),
        ]);
        setForecasts(f);
        setTrends(t);
        setBudget(b);
      } catch {
        setError('Failed to load forecast data. Ensure the forecasting worker has run.');
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  const chartData = trends
    ? trends.periods.map((period, i) => ({
        period,
        predicted: Math.round(trends.values[i] ?? 0),
        confidence: Math.round((trends.confidence_scores[i] ?? 0) * 100),
      }))
    : [];

  const utilizationPct = budget?.budget_utilization_pct ?? 0;
  const utilizationColor =
    utilizationPct >= 90 ? 'bg-rose-500' : utilizationPct >= 70 ? 'bg-amber-500' : 'bg-emerald-500';

  return (
    <AppLayout>
      {loading && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            {[0, 1].map((i) => (
              <div key={i} className="bg-white rounded-xl border border-slate-200 p-6">
                <LoadingSkeleton rows={2} />
              </div>
            ))}
          </div>
          <div className="bg-white rounded-xl border border-slate-200 p-6 h-80">
            <LoadingSkeleton rows={6} height="h-8" />
          </div>
        </div>
      )}

      {error && (
        <div className="rounded-xl bg-rose-50 border border-rose-200 p-6 text-rose-700">
          <p className="font-semibold">Error</p>
          <p className="text-sm mt-1">{error}</p>
        </div>
      )}

      {!loading && !error && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            <StatCard
              title="Forecasted Total (Next 30 Days)"
              value={`$${(budget?.forecasted_total ?? 0).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`}
              icon={<TrendingUp className="w-5 h-5 text-indigo-600" />}
              subtitle={`Budget cap: $${(budget?.budget_cap ?? 0).toLocaleString()}`}
            />
            <StatCard
              title="Budget Utilization"
              value={`${utilizationPct.toFixed(1)}%`}
              icon={<Target className="w-5 h-5 text-amber-500" />}
              trend={utilizationPct >= 80 ? 'up' : 'neutral'}
              trendValue={utilizationPct >= 80 ? 'Approaching budget cap' : 'Within target'}
            />
          </div>

          {/* Budget utilization bar */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
            <div className="flex justify-between mb-2">
              <span className="text-sm font-medium text-slate-700">Monthly Budget Utilization</span>
              <span className="text-sm font-semibold text-slate-800">{utilizationPct.toFixed(1)}%</span>
            </div>
            <div className="w-full bg-slate-100 rounded-full h-3">
              <div
                className={`h-3 rounded-full transition-all ${utilizationColor}`}
                style={{ width: `${Math.min(utilizationPct, 100)}%` }}
              />
            </div>
            <div className="flex justify-between mt-1">
              <span className="text-xs text-slate-400">$0</span>
              <span className="text-xs text-slate-400">${(budget?.budget_cap ?? 0).toLocaleString()}</span>
            </div>
          </div>

          {/* Forecast chart */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
            <h3 className="text-sm font-semibold text-slate-700 mb-5">Predicted Cost Trend</h3>
            {chartData.length === 0 ? (
              <div className="h-64 flex items-center justify-center text-slate-400 text-sm">
                No forecast data available. Run the forecasting worker to generate predictions.
              </div>
            ) : (
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={chartData}>
                    <defs>
                      <linearGradient id="predicted" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#6366F1" stopOpacity={0.2} />
                        <stop offset="95%" stopColor="#6366F1" stopOpacity={0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#F1F5F9" />
                    <XAxis dataKey="period" axisLine={false} tickLine={false} tick={{ fill: '#94A3B8', fontSize: 11 }} />
                    <YAxis axisLine={false} tickLine={false} tick={{ fill: '#94A3B8', fontSize: 12 }} tickFormatter={(v) => `$${(v / 1000).toFixed(0)}k`} />
                    <Tooltip
                      contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 12px rgba(0,0,0,0.1)', fontSize: 12 }}
                      formatter={(v: number, name: string) => [
                        name === 'predicted' ? `$${v.toLocaleString()}` : `${v}%`,
                        name === 'predicted' ? 'Predicted Cost' : 'Confidence',
                      ]}
                    />
                    <Area type="monotone" dataKey="predicted" stroke="#6366F1" strokeWidth={2} fill="url(#predicted)" />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            )}
          </div>

          {/* Forecast table */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-sm">
            <div className="px-6 py-4 border-b border-slate-100">
              <h3 className="text-sm font-semibold text-slate-700">Forecast Records</h3>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left">
                <thead>
                  <tr className="border-b border-slate-100 bg-slate-50">
                    <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">Period</th>
                    <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">Predicted Cost</th>
                    <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">Confidence Score</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {forecasts.slice(0, 30).map((f) => (
                    <tr key={f.id} className="hover:bg-slate-50 transition-colors">
                      <td className="px-6 py-3 text-sm font-medium text-slate-700">{f.forecast_period}</td>
                      <td className="px-6 py-3 text-sm text-slate-600">
                        ${f.predicted_cost.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                      </td>
                      <td className="px-6 py-3 text-sm text-slate-600">
                        {(f.confidence_score * 100).toFixed(1)}%
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </AppLayout>
  );
}
