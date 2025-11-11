import type { ChatMessage, ChatRequest, ChatResponse } from '@/types';
import { apiClient } from './client';

export const chatService = {
  /**
   * Send a message to the AI coach
   * Note: This is a placeholder until the AI endpoint is implemented
   */
  async sendMessage(request: ChatRequest): Promise<ChatResponse> {
    // This is a placeholder - implement when backend endpoint is ready
    try {
      const response = await apiClient.post<ChatResponse>('/ai/chat', request);
      return response.data;
    } catch (error) {
      // Return a mock response for now
      return {
        message: "I'm here to help you build better habits! The AI coach is coming soon.",
        suggested_action: 'stay_consistent',
        motivation_level: 7,
      };
    }
  },

  /**
   * Get chat history for a user
   */
  async getChatHistory(userId: string, limit: number = 50): Promise<ChatMessage[]> {
    // This is a placeholder - implement when backend endpoint is ready
    try {
      const response = await apiClient.get<ChatMessage[]>(
        `/ai/chat/history/${userId}?limit=${limit}`
      );
      return response.data;
    } catch (error) {
      return [];
    }
  },

  /**
   * Get personalized motivation message
   */
  async getMotivation(userId: string, habitId?: string): Promise<string> {
    // This is a placeholder - implement when backend endpoint is ready
    try {
      const endpoint = habitId
        ? `/ai/motivation?user_id=${userId}&habit_id=${habitId}`
        : `/ai/motivation?user_id=${userId}`;
      const response = await apiClient.get<{ message: string }>(endpoint);
      return response.data.message;
    } catch (error) {
      const motivationalMessages = [
        "You're doing great! Keep up the momentum! 🚀",
        "Every day is a new opportunity to build better habits! 💪",
        "Small consistent actions lead to big results! 🌟",
        "Stay committed to your goals - you've got this! ⭐",
      ];
      return motivationalMessages[Math.floor(Math.random() * motivationalMessages.length)];
    }
  },
};
