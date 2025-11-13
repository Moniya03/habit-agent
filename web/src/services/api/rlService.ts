/**
 * RL Service - Reinforcement Learning API calls
 * Handles chat parsing, recommendations, and RL statistics
 */

import type {
    Interaction,
    RLAgentStats,
    RLApiResponse,
    RLChatRequest,
    RLChatResponse,
    RLFeedbackRequest,
    RLFeedbackResponse,
    RLRecommendRequest,
    RLRecommendResponse,
} from '@/types';
import { apiClient } from './client';

export const rlService = {
  /**
   * Parse user chat message into structured context
   */
  async parseMessage(request: RLChatRequest): Promise<RLChatResponse> {
    const response = await apiClient.post<RLApiResponse<RLChatResponse>>(
      '/chat',
      request
    );
    return response.data.data;
  },

  /**
   * Get AI recommendation based on context
   */
  async getRecommendation(
    request: RLRecommendRequest
  ): Promise<RLRecommendResponse> {
    const response = await apiClient.post<RLApiResponse<RLRecommendResponse>>(
      '/chat/recommend',
      request
    );
    return response.data.data;
  },

  /**
   * Get RL statistics for a habit
   */
  async getStats(habitId: string): Promise<RLAgentStats> {
    const response = await apiClient.get<RLApiResponse<RLAgentStats>>(
      `/rl/stats/${habitId}`
    );
    return response.data.data;
  },

  /**
   * Get interaction history for a habit
   */
  async getInteractions(
    habitId: string,
    limit: number = 50
  ): Promise<Interaction[]> {
    const response = await apiClient.get<RLApiResponse<Interaction[]>>(
      `/rl/interactions/${habitId}?limit=${limit}`
    );
    return response.data.data;
  },

  /**
   * Provide manual feedback for an interaction
   */
  async provideFeedback(
    request: RLFeedbackRequest
  ): Promise<RLFeedbackResponse> {
    const response = await apiClient.post<RLApiResponse<RLFeedbackResponse>>(
      '/rl/feedback',
      request
    );
    return response.data.data;
  },

  /**
   * Chat with AI coach - simplified flow
   * Combines parsing and recommendation in one call
   */
  async chatWithCoach(
    message: string,
    userId: string,
    habitId: string
  ): Promise<RLRecommendResponse> {
    // Step 1: Parse message
    const chatRequest: RLChatRequest = {
      message,
      user_id: userId,
      habit_id: habitId,
    };

    const parsed = await this.parseMessage(chatRequest);

    // Step 2: Get recommendation
    const recommendRequest: RLRecommendRequest = {
      user_id: userId,
      habit_id: habitId,
      context: parsed.parsed_context,
    };

    const recommendation = await this.getRecommendation(recommendRequest);

    return recommendation;
  },
};
