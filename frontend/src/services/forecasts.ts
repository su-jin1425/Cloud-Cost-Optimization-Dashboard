import { api } from './api';
import { BudgetSummary, CostForecast, ForecastTrends } from '@/types';

export async function getMonthlyForecasts(): Promise<CostForecast[]> {
  const response = await api.get('/forecast/monthly');
  return response.data;
}

export async function getForecastTrends(): Promise<ForecastTrends> {
  const response = await api.get('/forecast/trends');
  return response.data;
}

export async function getBudgetSummary(): Promise<BudgetSummary> {
  const response = await api.get('/forecast/budgets');
  return response.data;
}
