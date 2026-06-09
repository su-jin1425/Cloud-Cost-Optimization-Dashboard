export interface User {
  id: number;
  name: string;
  email: string;
  role: string;
}

export interface CloudAccount {
  id: number;
  provider: string;
  account_name: string;
  account_identifier: string;
  created_at: string;
}

export interface CloudCost {
  id: number;
  account_id: number;
  service_name: string;
  resource_type: string;
  cost_amount: number;
  billing_date: string;
}

export interface CostOverview {
  total_cost_mtd: number;
  total_cost_previous_month: number;
  month_over_month_change_pct: number;
  by_provider: Record<string, number>;
  by_service: Record<string, number>;
}

export interface OptimizationRecommendation {
  id: number;
  account_id: number;
  recommendation_type: string;
  estimated_savings: number;
  recommendation_payload: Record<string, any>;
  created_at: string;
}

export interface AnomalyEvent {
  id: number;
  account_id: number;
  anomaly_type: string;
  anomaly_score: number;
  detected_at: string;
}

export interface CostForecast {
  id: number;
  account_id: number;
  forecast_period: string;
  predicted_cost: number;
  confidence_score: number;
  created_at: string;
}

export interface KubernetesCost {
  id: number;
  cluster_name: string;
  namespace: string;
  pod_name: string;
  cpu_cost: number;
  memory_cost: number;
  created_at: string;
}

export interface ForecastTrends {
  periods: string[];
  values: number[];
  confidence_scores: number[];
}

export interface BudgetSummary {
  forecasted_total: number;
  budget_utilization_pct: number;
  budget_cap: number;
}

export interface SavingsSummary {
  total_estimated_savings: number;
}
