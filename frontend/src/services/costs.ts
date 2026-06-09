import { api } from './api';
import { CloudCost, CostOverview } from '@/types';

export async function getCostOverview(): Promise<CostOverview> {
  const response = await api.get('/costs/overview');
  return response.data;
}

export async function getCostsByProvider(
  provider: 'aws' | 'azure' | 'gcp',
  skip = 0,
  limit = 200
): Promise<CloudCost[]> {
  const response = await api.get(`/costs/${provider}`, {
    params: { skip, limit },
  });
  return response.data;
}

export async function getKubernetesCosts(): Promise<{
  clusters: string[];
  namespace_totals: Record<string, number>;
  records: any[];
}> {
  const response = await api.get('/costs/kubernetes');
  return response.data;
}
