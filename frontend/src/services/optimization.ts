import { api } from './api';
import { AnomalyEvent, OptimizationRecommendation, SavingsSummary } from '@/types';

export async function getRecommendations(
  skip = 0,
  limit = 100
): Promise<OptimizationRecommendation[]> {
  const response = await api.get('/optimization/recommendations', {
    params: { skip, limit },
  });
  return response.data;
}

export async function getTotalSavings(): Promise<SavingsSummary> {
  const response = await api.get('/optimization/savings');
  return response.data;
}

export async function getAnomalies(limit = 50): Promise<AnomalyEvent[]> {
  const response = await api.get('/optimization/anomalies', {
    params: { limit },
  });
  return response.data;
}
