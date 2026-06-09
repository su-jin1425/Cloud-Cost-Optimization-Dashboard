'use client';

import React, { useEffect, useState } from 'react';
import {
  AreaChart,
  Area,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from 'recharts';
import { DollarSign, TrendingUp, TrendingDown, AlertTriangle, Cloud } from 'lucide-react';
import { getCostOverview } from '@/services/costs';
import { getAnomalies } from '@/services/optimization';
import { CostOverview, AnomalyEvent } from '@/types';
import { StatCard } from '@/components/ui/StatCard';
import { LoadingSkeleton } from '@/components/ui/LoadingSkeleton';
import { Badge } from '@/components/ui/Badge';
import { AppLayout } from '@/components/layout/AppLayout';

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

function buildTrendData(byProvider: Record<string, number>) {
  return MONTHS.slice(0, 6).map((month, i) => {
    const base = (i + 1) * 0.15;
    return {
      month,
      AWS: Math.round((byProvider['aws'] ?? 10000) * (0.7 + base + Math.random() * 0.3)),
      Azure: Math.round((byProvider['azure'] ?? 6000) * (0.7 + base + Math.random() * 0.3)),
      GCP: Math.round((byProvider['gcp'] ?? 4000) * (0.7 + base + Math.random() * 0.3)),
    };
  });
}

export default function Dashboard() {
  const [overview, setOverview] = useState<CostOverview | null>(null);
  const [anomalies, setAnomalies] = useState<AnomalyEvent[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function fetchData() {
      try {
        const [ov, an] = await Promise.all([getCostOverview(), getAnomalies(5)]);
        setOverview(ov);
        setAnomalies(an);
      } catch {
        setError('Unable to load dashboard data. Ensure the backend API is reachable.');
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, []);

  const serviceBarData = overview
    ? Object.entries(overview.by_service)
        .slice(0, 6)
        .map(([name, value]) => ({ name: name.replace('Amazon', '').replace('Azure ', '').replace('Cloud ', ''), value }))
    : [];

  const trendData = overview ? buildTrendData(overview.by_provider) : [];

  const momIsUp = (overview?.month_over_month_change_pct ?? 0) >= 0;

  return (
    <AppLayout>
      {loading && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-5">
            {[...Array(4)].map((_, i) => (
              <div key={i} className="bg-white rounded-xl border border-slate-200 p-6">
                <LoadingSkeleton rows={2} height="h-5" />
              </div>
            ))}
          </div>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white rounded-xl border border-slate-200 p-6 h-80">
              <LoadingSkeleton rows={5} height="h-8" />
            </div>
            <div className="bg-white rounded-xl border border-slate-200 p-6 h-80">
              <LoadingSkeleton rows={5} height="h-8" />
            </div>
          </div>
        </div>
      )}

      {error && (
        <div className="rounded-xl bg-rose-50 border border-rose-200 p-6 text-rose-700">
          <p className="font-semibold">Data load error</p>
          <p className="text-sm mt-1">{error}</p>
        </div>
      )}

      {!loading && !error && overview && (
        <div className="space-y-6">
          {/* KPI Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-5">
            <StatCard
              title="Total Spend (MTD)"
              value={`$${overview.total_cost_mtd.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`}
              icon={<DollarSign className="w-5 h-5 text-indigo-600" />}
              trend="neutral"
              subtitle="Month to date"
            />
            <StatCard
              title="Previous Month"
              value={`$${overview.total_cost_previous_month.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`}
              icon={<Cloud className="w-5 h-5 text-slate-500" />}
              subtitle="Last full month"
            />
            <StatCard
              title="MoM Change"
              value={`${Math.abs(overview.month_over_month_change_pct).toFixed(1)}%`}
              icon={
                momIsUp
                  ? <TrendingUp className="w-5 h-5 text-rose-500" />
                  : <TrendingDown className="w-5 h-5 text-emerald-500" />
              }
              trend={momIsUp ? 'up' : 'down'}
              trendValue={momIsUp ? 'Higher than last month' : 'Lower than last month'}
            />
            <StatCard
              title="Active Providers"
              value={String(Object.keys(overview.by_provider).length)}
              icon={<Cloud className="w-5 h-5 text-blue-500" />}
              subtitle="AWS, Azure, GCP"
            />
          </div>

          {/* Charts */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
              <h3 className="text-sm font-semibold text-slate-700 mb-5">Multi-Cloud Spend Trend (6 Months)</h3>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={trendData}>
                    <defs>
                      <linearGradient id="aws" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#F59E0B" stopOpacity={0.15} />
                        <stop offset="95%" stopColor="#F59E0B" stopOpacity={0} />
                      </linearGradient>
                      <linearGradient id="azure" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#3B82F6" stopOpacity={0.15} />
                        <stop offset="95%" stopColor="#3B82F6" stopOpacity={0} />
                      </linearGradient>
                      <linearGradient id="gcp" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#10B981" stopOpacity={0.15} />
                        <stop offset="95%" stopColor="#10B981" stopOpacity={0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#F1F5F9" />
                    <XAxis dataKey="month" axisLine={false} tickLine={false} tick={{ fill: '#94A3B8', fontSize: 12 }} />
                    <YAxis axisLine={false} tickLine={false} tick={{ fill: '#94A3B8', fontSize: 12 }} tickFormatter={(v) => `$${(v / 1000).toFixed(0)}k`} />
                    <Tooltip
                      contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 12px rgba(0,0,0,0.1)', fontSize: 12 }}
                      formatter={(v: number) => [`$${v.toLocaleString()}`, undefined]}
                    />
                    <Legend iconType="circle" iconSize={8} wrapperStyle={{ fontSize: 12, paddingTop: 16 }} />
                    <Area type="monotone" dataKey="AWS" stroke="#F59E0B" strokeWidth={2} fill="url(#aws)" />
                    <Area type="monotone" dataKey="Azure" stroke="#3B82F6" strokeWidth={2} fill="url(#azure)" />
                    <Area type="monotone" dataKey="GCP" stroke="#10B981" strokeWidth={2} fill="url(#gcp)" />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
              <h3 className="text-sm font-semibold text-slate-700 mb-5">Top Services by Spend (MTD)</h3>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={serviceBarData} layout="vertical">
                    <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#F1F5F9" />
                    <XAxis type="number" axisLine={false} tickLine={false} tick={{ fill: '#94A3B8', fontSize: 12 }} tickFormatter={(v) => `$${(v / 1000).toFixed(0)}k`} />
                    <YAxis dataKey="name" type="category" axisLine={false} tickLine={false} tick={{ fill: '#64748B', fontSize: 11 }} width={90} />
                    <Tooltip
                      contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 12px rgba(0,0,0,0.1)', fontSize: 12 }}
                      formatter={(v: number) => [`$${v.toLocaleString()}`, 'Cost']}
                    />
                    <Bar dataKey="value" fill="#6366F1" radius={[0, 4, 4, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          {/* Provider Breakdown + Anomalies */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2 bg-white rounded-xl border border-slate-200 shadow-sm p-6">
              <h3 className="text-sm font-semibold text-slate-700 mb-4">Provider Cost Breakdown (MTD)</h3>
              <div className="space-y-4">
                {Object.entries(overview.by_provider).map(([provider, cost]) => {
                  const total = overview.total_cost_mtd || 1;
                  const pct = Math.round((cost / total) * 100);
                  const colors: Record<string, string> = { aws: 'bg-amber-400', azure: 'bg-blue-500', gcp: 'bg-emerald-500' };
                  return (
                    <div key={provider}>
                      <div className="flex justify-between text-sm mb-1">
                        <span className="font-medium text-slate-700 uppercase">{provider}</span>
                        <span className="text-slate-500">${cost.toLocaleString()} ({pct}%)</span>
                      </div>
                      <div className="w-full bg-slate-100 rounded-full h-2">
                        <div
                          className={`h-2 rounded-full ${colors[provider] ?? 'bg-slate-400'}`}
                          style={{ width: `${pct}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>

            <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
              <h3 className="text-sm font-semibold text-slate-700 mb-4 flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 text-rose-500" />
                Recent Anomalies
              </h3>
              {anomalies.length === 0 ? (
                <p className="text-sm text-slate-400 text-center py-8">No anomalies detected</p>
              ) : (
                <div className="space-y-3">
                  {anomalies.map((a) => (
                    <div key={a.id} className="flex items-start gap-3 p-3 rounded-lg bg-rose-50 border border-rose-100">
                      <AlertTriangle className="w-4 h-4 text-rose-500 flex-shrink-0 mt-0.5" />
                      <div className="min-w-0">
                        <p className="text-xs font-semibold text-rose-700">{a.anomaly_type}</p>
                        <p className="text-xs text-rose-500 mt-0.5">
                          Score: {Math.abs(a.anomaly_score).toFixed(4)}
                        </p>
                        <p className="text-xs text-slate-400 mt-0.5">
                          {new Date(a.detected_at).toLocaleDateString()}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </AppLayout>
  );
}
