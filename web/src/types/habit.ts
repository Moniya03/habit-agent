// Type definitions for Habit entities - matches backend schemas exactly
export interface Habit {
  id: string;
  user_id: string;
  name: string;
  goal?: string | null;
  time_preference?: string | null;
  category?: string | null;
  is_active: boolean;
  current_streak: number;
  best_streak: number;
  total_completions: number;
  last_completed_at?: string | null;
  created_at: string;
}

export interface HabitCreate {
  name: string;
  goal?: string | null;
  time_preference?: 'morning' | 'afternoon' | 'evening' | 'anytime' | null;
  category?: string | null;
}

export interface HabitUpdate {
  name?: string;
  goal?: string | null;
  time_preference?: 'morning' | 'afternoon' | 'evening' | 'anytime' | null;
  category?: string | null;
  is_active?: boolean;
}

// Matches HabitDetailResponse from backend
export interface HabitDetail extends Habit {
  current_streak: number;
  total_logs: number;
  completion_rate: number;
}

export interface ApiResponse<T> {
  success: boolean;
  message: string;
  data: T;
}
