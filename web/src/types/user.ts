// Type definitions for User and Chat
export interface User {
  id: string;
  username: string;
  email: string;
  is_active: boolean;
  created_at: string;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
}

export interface ChatRequest {
  user_id: string;
  message: string;
  context?: {
    habit_id?: string;
    recent_progress?: boolean;
  };
}

export interface ChatResponse {
  message: string;
  suggested_action?: string;
  motivation_level?: number;
}
