'use client';

import React, { useEffect, useState } from 'react';
import { Cloud, Plus, Trash2, X } from 'lucide-react';
import { listAccounts, createAccount, deleteAccount } from '@/services/accounts';
import { CloudAccount } from '@/types';
import { Badge } from '@/components/ui/Badge';
import { LoadingSkeleton } from '@/components/ui/LoadingSkeleton';
import { AppLayout } from '@/components/layout/AppLayout';

type BadgeVariant = 'warning' | 'info' | 'success';

const providerBadge: Record<string, { label: string; variant: BadgeVariant }> = {
  aws: { label: 'AWS', variant: 'warning' },
  azure: { label: 'Azure', variant: 'info' },
  gcp: { label: 'GCP', variant: 'success' },
};

const PROVIDERS = ['aws', 'azure', 'gcp'];

export default function AccountsPage() {
  const [accounts, setAccounts] = useState<CloudAccount[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);

  const [form, setForm] = useState({
    provider: 'aws',
    account_name: '',
    account_identifier: '',
  });

  useEffect(() => {
    fetchAccounts();
  }, []);

  async function fetchAccounts() {
    try {
      const data = await listAccounts();
      setAccounts(data);
    } catch {
      setError('Failed to load cloud accounts.');
    } finally {
      setLoading(false);
    }
  }

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    setFormError(null);
    if (!form.account_name.trim() || !form.account_identifier.trim()) {
      setFormError('All fields are required.');
      return;
    }
    setSubmitting(true);
    try {
      const created = await createAccount(form);
      setAccounts((prev) => [...prev, created]);
      setShowForm(false);
      setForm({ provider: 'aws', account_name: '', account_identifier: '' });
    } catch (err: any) {
      setFormError(
        err?.response?.data?.detail ?? 'Failed to create account. Identifier may already exist.'
      );
    } finally {
      setSubmitting(false);
    }
  }

  async function handleDelete(id: number) {
    if (!confirm('Remove this cloud account? This action cannot be undone.')) return;
    try {
      await deleteAccount(id);
      setAccounts((prev) => prev.filter((a) => a.id !== id));
    } catch {
      alert('Failed to delete account. You may not have Admin privileges.');
    }
  }

  return (
    <AppLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-lg font-semibold text-slate-800">Cloud Accounts</h2>
            <p className="text-sm text-slate-500 mt-0.5">
              Manage connected AWS, Azure, and GCP accounts for cost ingestion.
            </p>
          </div>
          <button
            onClick={() => setShowForm(true)}
            className="inline-flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white text-sm font-medium rounded-lg hover:bg-indigo-700 transition-colors"
          >
            <Plus className="w-4 h-4" />
            Add Account
          </button>
        </div>

        {/* Add account form */}
        {showForm && (
          <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-sm font-semibold text-slate-700">Register New Cloud Account</h3>
              <button
                onClick={() => { setShowForm(false); setFormError(null); }}
                className="text-slate-400 hover:text-slate-600"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            {formError && (
              <div className="mb-4 p-3 bg-rose-50 border border-rose-200 text-rose-700 text-sm rounded-lg">
                {formError}
              </div>
            )}
            <form onSubmit={handleCreate} className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label className="block text-xs font-medium text-slate-600 mb-1">
                  Cloud Provider
                </label>
                <select
                  value={form.provider}
                  onChange={(e) => setForm((f) => ({ ...f, provider: e.target.value }))}
                  className="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm text-slate-700 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                >
                  {PROVIDERS.map((p) => (
                    <option key={p} value={p}>{p.toUpperCase()}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-600 mb-1">
                  Account Name
                </label>
                <input
                  type="text"
                  placeholder="e.g. Production AWS"
                  value={form.account_name}
                  onChange={(e) => setForm((f) => ({ ...f, account_name: e.target.value }))}
                  className="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm text-slate-700 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-600 mb-1">
                  Account Identifier
                </label>
                <input
                  type="text"
                  placeholder="e.g. 123456789012"
                  value={form.account_identifier}
                  onChange={(e) => setForm((f) => ({ ...f, account_identifier: e.target.value }))}
                  className="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm text-slate-700 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>
              <div className="md:col-span-3 flex justify-end">
                <button
                  type="submit"
                  disabled={submitting}
                  className="px-5 py-2 bg-indigo-600 text-white text-sm font-medium rounded-lg hover:bg-indigo-700 disabled:opacity-50 transition-colors"
                >
                  {submitting ? 'Creating...' : 'Create Account'}
                </button>
              </div>
            </form>
          </div>
        )}

        {/* Error */}
        {error && (
          <div className="rounded-xl bg-rose-50 border border-rose-200 p-6 text-rose-700">
            <p className="text-sm">{error}</p>
          </div>
        )}

        {/* Accounts table */}
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm">
          <div className="px-6 py-4 border-b border-slate-100">
            <h3 className="text-sm font-semibold text-slate-700">
              Registered Accounts ({accounts.length})
            </h3>
          </div>

          {loading ? (
            <div className="p-6"><LoadingSkeleton rows={5} /></div>
          ) : accounts.length === 0 ? (
            <div className="py-16 text-center">
              <Cloud className="w-10 h-10 mx-auto mb-3 text-slate-300" />
              <p className="text-sm text-slate-400">
                No cloud accounts registered. Add your first account above.
              </p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left">
                <thead>
                  <tr className="border-b border-slate-100 bg-slate-50">
                    <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">Provider</th>
                    <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">Account Name</th>
                    <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">Identifier</th>
                    <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide">Added</th>
                    <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide text-right">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {accounts.map((account) => {
                    const badge = providerBadge[account.provider] ?? { label: account.provider.toUpperCase(), variant: 'neutral' as any };
                    return (
                      <tr key={account.id} className="hover:bg-slate-50 transition-colors">
                        <td className="px-6 py-4">
                          <Badge label={badge.label} variant={badge.variant} />
                        </td>
                        <td className="px-6 py-4 text-sm font-medium text-slate-700">{account.account_name}</td>
                        <td className="px-6 py-4 text-sm font-mono text-slate-500">{account.account_identifier}</td>
                        <td className="px-6 py-4 text-sm text-slate-400">
                          {new Date(account.created_at).toLocaleDateString()}
                        </td>
                        <td className="px-6 py-4 text-right">
                          <button
                            onClick={() => handleDelete(account.id)}
                            className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-rose-600 bg-rose-50 rounded-lg hover:bg-rose-100 transition-colors"
                          >
                            <Trash2 className="w-3.5 h-3.5" />
                            Remove
                          </button>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </AppLayout>
  );
}
