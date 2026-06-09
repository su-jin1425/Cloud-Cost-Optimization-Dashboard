'use client';

import React, { useEffect, useState } from 'react';
import { ShieldAlert, DollarSign } from 'lucide-react';
import { getRecommendations, getTotalSavings } from '@/services/optimization';
import { OptimizationRecommendation, SavingsSummary } from '@/types';
import { Badge } from '@/components/ui/Badge';
import { LoadingSkeleton } from '@/components/ui/LoadingSkeleton';
import { StatCard } from '@/components/ui/StatCard';
import { AppLayout } from '@/components/layout/AppLayout';

type BadgeVariant = 'danger' | 'warning' | 'info' | 'neutral';

const typeVariant: Record<string, BadgeVariant> = {
  'Idle Resource': 'danger',
  Rightsizing: 'warning',
  'Reserved Instance': 'info',
  'Spot Instance': 'info',
};

export default function OptimizationPage() {
  const [recommendations, setRecommendations] = useState<OptimizationRecommendation[]>([]);
  const [savings, setSavings] = useState<SavingsSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const [recs, sav] = await Promise.all([getRecommendations(), getTotalSavings()]);
        setRecommendations(recs);
        setSavings(sav);
      } catch {
        setError('Failed to load optimization data.');
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  return (
    <AppLayout>
      {loading && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            <div className="bg-white rounded-xl border border-slate-200 p-6"><LoadingSkeleton rows={2} /></div>
            <div className="bg-white rounded-xl border border-slate-200 p-6"><LoadingSkeleton rows={2} /></div>
          </div>
          <div className="bg-white rounded-xl border border-slate-200 p-6"><LoadingSkeleton rows={8} /></div>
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
              title="Total Estimated Savings"
              value={`$${(savings?.total_estimated_savings ?? 0).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`}
              subtitle="Across all active recommendations"
              icon={<DollarSign className="w-5 h-5 text-emerald-600" />}
              trend="down"
              trendValue="Potential monthly reduction"
            />
            <StatCard
              title="Active Recommendations"
              value={String(recommendations.length)}
              subtitle="Pending review and action"
              icon={<ShieldAlert className="w-5 h-5 text-amber-500" />}
            />
          </div>

          <div className="bg-white rounded-xl border border-slate-200 shadow-sm">
            <div className="px-6 py-4 border-b border-slate-100">
              <h3 className="text-sm font-semibold text-slate-700">Optimization Recommendations</h3>
            </div>

            {recommendations.length === 0 ? (
              <div className="py-16 text-center text-slate-400">
                <ShieldAlert className="w-10 h-10 mx-auto mb-3 opacity-30" />
                <p className="text-sm">No recommendations at this time. Run the optimization worker to generate insights.</p>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left">
                  <thead>
                    <tr className="border-b border-slate-100 bg-slate-50">
                      <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">Resource</th>
                      <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">Type</th>
                      <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">Recommendation</th>
                      <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">Est. Savings/mo</th>
                      <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">Detected</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {recommendations.map((rec) => (
                      <tr key={rec.id} className="hover:bg-slate-50 transition-colors">
                        <td className="px-6 py-4 text-sm font-mono text-slate-700">
                          {rec.recommendation_payload?.resource_id ?? `rec-${rec.id}`}
                        </td>
                        <td className="px-6 py-4">
                          <Badge
                            label={rec.recommendation_type}
                            variant={typeVariant[rec.recommendation_type] ?? 'neutral'}
                          />
                        </td>
                        <td className="px-6 py-4 text-sm text-slate-600">
                          {rec.recommendation_payload?.action ?? 'Review resource utilization'}
                        </td>
                        <td className="px-6 py-4 text-sm font-semibold text-emerald-600">
                          ${rec.estimated_savings.toFixed(2)}
                        </td>
                        <td className="px-6 py-4 text-sm text-slate-400">
                          {new Date(rec.created_at).toLocaleDateString()}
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
