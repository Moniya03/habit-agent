// Type definitions for Habit entities
export interface Habit {
  id: string;
  user_id: string;
  name: string;
  goal?: string;
  time_preference?: string;
  category?: string;
  is_active: boolean;
  created_at: string;
}

export interface HabitCreate {
  user_id: string;
  name: string;
  goal?: string;
  time_preference?: 'morning' | 'afternoon' | 'evening' | 'anytime';
  category?: string;
}

export interface HabitUpdate {
  name?: string;
  goal?: string;
  time_preference?: 'morning' | 'afternoon' | 'evening' | 'anytime';
  category?: string;
  is_active?: boolean;
}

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
