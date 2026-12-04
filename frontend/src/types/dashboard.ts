export interface DashboardStats {
  total_projects: number;
  total_tasks: number;
  completed_tasks: number;
  pending_tasks: number;
}

export interface RecurrenceAnalytics {
  recurrence_rule_id: number;
  title: string;
  total_occurrences: number;
  completed_occurrences: number;
  pending_occurrences: number;
  wont_do_occurrences: number;
  completion_rate: number;
  rank: number;
} 