// Type definitions for RL Stats and Analytics
export interface RLStats {
  id: string;
  user_id: string;
  habit_id: string;
  habit_name: string;
  total_interactions: number;
  average_reward: number;
  best_action: string | null;
  action_performance: Record<string, ActionPerformance>;
  updated_at: string;
}

export interface ActionPerformance {
  count: number;
  avg_reward: number;
}

export interface AnalyticsSummary {
  total_habits: number;
  active_habits: number;
  total_logs: number;
  overall_completion_rate: number;
  current_active_streaks: number;
  longest_streak: StreakInfo;
}

export interface StreakInfo {
  habit_name: string;
  streak_count: number;
}

export interface ChartData {
  date: string;
  completed: number;
  total: number;
}
