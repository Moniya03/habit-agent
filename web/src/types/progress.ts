// Type definitions for Progress Log entities
export interface ProgressLog {
  id: string;
  user_id: string;
  habit_id: string;
  log_date: string;
  completed: boolean;
  streak: number;
  sentiment?: string;
  notes?: string;
  created_at: string;
}

export interface ProgressCreate {
  user_id: string;
  habit_id: string;
  completed: boolean;
  log_date?: string;
  sentiment?: 'motivated' | 'neutral' | 'struggling' | 'accomplished';
  notes?: string;
}

export interface HabitProgress {
  habit_id: string;
  habit_name: string;
  current_streak: number;
  longest_streak: number;
  total_logs: number;
  completed_count: number;
  completion_rate: number;
  recent_logs: ProgressLog[];
}
