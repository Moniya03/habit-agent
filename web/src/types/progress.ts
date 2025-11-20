// Type definitions for Progress Log entities - matches backend schemas exactly
export interface ProgressLog {
  id: string;
  user_id: string;
  habit_id: string;
  log_date: string; // date string in YYYY-MM-DD format
  completed: boolean;
  streak: number;
  sentiment?: string | null;
  notes?: string | null;
  created_at: string; // ISO datetime string
}

export interface ProgressCreate {
  habit_id: string;
  completed: boolean;
  log_date?: string | null; // date string in YYYY-MM-DD format
  sentiment?: 'motivated' | 'neutral' | 'struggling' | 'accomplished' | null;
  notes?: string | null;
}

export interface ProgressUpdate {
  completed?: boolean;
  log_date?: string | null;
  sentiment?: 'motivated' | 'neutral' | 'struggling' | 'accomplished' | null;
  notes?: string | null;
}

// Matches HabitProgressResponse from backend
export interface HabitProgress {
  habit_id: string;
  habit_name: string;
  current_streak: number;
  longest_streak: number;
  total_logs: number;
  completed_count: number;
  completion_rate: number; // 0-100
  recent_logs: ProgressLog[];
}
