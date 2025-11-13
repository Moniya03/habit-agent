/**
 * RL (Reinforcement Learning) Types
 * Types for the AI-powered habit recommendation system
 */

// Context for RL decision-making
export interface RLContext {
  habit_name: string;
  sentiment: string;
  intent: string;
  time_of_day: string;
  streak: number;
}

// Chat request to parse user message
export interface RLChatRequest {
  message: string;
  user_id: string;
  habit_id: string;
}

// Parsed context response
export interface RLChatResponse {
  parsed_context: RLContext;
}

// Recommendation request
export interface RLRecommendRequest {
  user_id: string;
  habit_id: string;
  context: RLContext;
}

// RL action types
export type RLAction =
  | 'send_reminder'
  | 'send_tip'
  | 'send_quote'
  | 'send_celebration'
  | 'send_reflection_question'
  | 'reduce_load'
  | 'switch_to_easy_variant'
  | 'stay_silent'
  | 'show_dashboard_notification'
  | 'schedule_future_reminder';

// Recommendation response
export interface RLRecommendResponse {
  action: RLAction;
  message: string;
  interaction_id?: string;
}

// Action statistics
export interface ActionStats {
  mean_reward: number;
  count: number;
  ucb_score: number;
}

// RL statistics for a habit
export interface RLAgentStats {
  habit_id: string;
  total_interactions: number;
  average_reward: number;
  best_action: string | null;
  action_stats: Record<RLAction, ActionStats>;
  updated_at: string;
}

// Interaction history item
export interface Interaction {
  id: string;
  context: RLContext;
  action: RLAction;
  reward: number;
  timestamp: string;
}

// Feedback request
export interface RLFeedbackRequest {
  interaction_id: string;
  reward: number;
}

// Feedback response
export interface RLFeedbackResponse {
  success: boolean;
  message: string;
  interaction_id: string;
  reward: number;
}

// RL API Response wrapper
export interface RLApiResponse<T> {
  success: boolean;
  message: string;
  data: T;
}
