'use client';

import React, { useEffect, useState } from 'react';
import { PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { Server } from 'lucide-react';
import { getKubernetesCosts } from '@/services/costs';
import { KubernetesCost } from '@/types';
import { LoadingSkeleton } from '@/components/ui/LoadingSkeleton';
import { StatCard } from '@/components/ui/StatCard';
import { AppLayout } from '@/components/layout/AppLayout';

const PIE_COLORS = ['#6366F1', '#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899'];

export default function KubernetesPage() {
  const [clusters, setClusters] = useState<string[]>([]);
  const [namespaceTotals, setNamespaceTotals] = useState<Record<string, number>>({});
  const [records, setRecords] = useState<KubernetesCost[]>([]);
  const [selectedCluster, setSelectedCluster] = useState<string>('all');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const data = await getKubernetesCosts();
        setClusters(data.clusters ?? []);
        setNamespaceTotals(data.namespace_totals ?? {});
        setRecords(data.records ?? []);
      } catch {
        setError('Failed to load Kubernetes cost data.');
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  const pieData = Object.entries(namespaceTotals).map(([name, value]) => ({ name, value }));

  const totalCost = Object.values(namespaceTotals).reduce((a, b) => a + b, 0);

  const filteredRecords =
    selectedCluster === 'all'
      ? records
      : records.filter((r) => r.cluster_name === selectedCluster);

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
          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            <StatCard
              title="Total Kubernetes Cost"
              value={`$${totalCost.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`}
              icon={<Server className="w-5 h-5 text-indigo-600" />}
              subtitle="Across all clusters and namespaces"
            />
            <StatCard
              title="Active Clusters"
              value={String(clusters.length)}
              icon={<Server className="w-5 h-5 text-blue-500" />}
              subtitle="Monitored clusters"
            />
            <StatCard
              title="Tracked Namespaces"
              value={String(Object.keys(namespaceTotals).length)}
              icon={<Server className="w-5 h-5 text-emerald-500" />}
              subtitle="With cost allocation"
            />
          </div>

          {/* Cluster filter + Pie chart */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
              <h3 className="text-sm font-semibold text-slate-700 mb-5">Namespace Cost Distribution</h3>
              {pieData.length === 0 ? (
                <div className="h-64 flex items-center justify-center text-slate-400 text-sm">
                  No namespace data available. Ensure the Kubernetes cost worker has run.
                </div>
              ) : (
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={pieData}
                        cx="50%"
                        cy="50%"
                        innerRadius={55}
                        outerRadius={90}
                        paddingAngle={3}
                        dataKey="value"
                      >
                        {pieData.map((_, index) => (
                          <Cell key={`cell-${index}`} fill={PIE_COLORS[index % PIE_COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip
                        contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 12px rgba(0,0,0,0.1)', fontSize: 12 }}
                        formatter={(v: number) => [`$${v.toFixed(2)}`, 'Cost']}
                      />
                      <Legend iconType="circle" iconSize={8} wrapperStyle={{ fontSize: 12 }} />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              )}
            </div>

            <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
              <h3 className="text-sm font-semibold text-slate-700 mb-4">Namespace Cost Summary</h3>
              <div className="space-y-3">
                {Object.entries(namespaceTotals).slice(0, 8).map(([ns, cost], i) => (
                  <div key={ns} className="flex items-center justify-between py-2 border-b border-slate-50 last:border-0">
                    <div className="flex items-center gap-2">
                      <div
                        className="w-2.5 h-2.5 rounded-full flex-shrink-0"
                        style={{ backgroundColor: PIE_COLORS[i % PIE_COLORS.length] }}
                      />
                      <span className="text-sm font-medium text-slate-700">{ns}</span>
                    </div>
                    <span className="text-sm font-semibold text-slate-800">
                      ${cost.toFixed(2)}
                    </span>
                  </div>
                ))}
                {Object.keys(namespaceTotals).length === 0 && (
                  <p className="text-sm text-slate-400 text-center py-8">No namespace data</p>
                )}
              </div>
            </div>
          </div>

          {/* Cluster selector + records table */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-sm">
            <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between">
              <h3 className="text-sm font-semibold text-slate-700">Pod-Level Cost Records</h3>
              <select
                value={selectedCluster}
                onChange={(e) => setSelectedCluster(e.target.value)}
                className="text-sm border border-slate-200 rounded-lg px-3 py-1.5 text-slate-700 focus:outline-none focus:ring-2 focus:ring-indigo-500"
              >
                <option value="all">All Clusters</option>
                {clusters.map((c) => (
                  <option key={c} value={c}>{c}</option>
                ))}
              </select>
            </div>
            {filteredRecords.length === 0 ? (
              <div className="py-16 text-center text-slate-400 text-sm">
                No pod-level records found. Run the Kubernetes cost ingestion task to populate data.
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left">
                  <thead>
                    <tr className="border-b border-slate-100 bg-slate-50">
                      <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">Cluster</th>
                      <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">Namespace</th>
                      <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">Pod</th>
                      <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide text-right">CPU Cost</th>
                      <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide text-right">Memory Cost</th>
                      <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide text-right">Total</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {filteredRecords.slice(0, 100).map((r) => (
                      <tr key={r.id} className="hover:bg-slate-50 transition-colors">
                        <td className="px-6 py-3 text-sm text-slate-700">{r.cluster_name}</td>
                        <td className="px-6 py-3 text-sm text-slate-600">{r.namespace}</td>
                        <td className="px-6 py-3 text-sm font-mono text-slate-600">{r.pod_name ?? '-'}</td>
                        <td className="px-6 py-3 text-sm text-slate-600 text-right">${r.cpu_cost.toFixed(4)}</td>
                        <td className="px-6 py-3 text-sm text-slate-600 text-right">${r.memory_cost.toFixed(4)}</td>
                        <td className="px-6 py-3 text-sm font-semibold text-slate-800 text-right">
                          ${(r.cpu_cost + r.memory_cost).toFixed(4)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      )}
    </AppLayout>
  );
}
