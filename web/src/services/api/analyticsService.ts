import type { AnalyticsSummary, ApiResponse, ChartData, RLStats } from '@/types';
import { apiClient, extractData } from './client';

export const analyticsService = {
  /**
   * Get RL statistics for a specific habit
   */
  async getRLStats(habitId: string): Promise<RLStats> {
    const response = await apiClient.get<ApiResponse<RLStats>>(`/stats/${habitId}`);
    return extractData(response);
  },

  /**
   * Get analytics summary for a user
   * Note: This endpoint might need to be implemented in the backend
   */
  async getSummary(userId: string): Promise<AnalyticsSummary> {
    // This is a placeholder - implement when backend endpoint is ready
    const response = await apiClient.get<ApiResponse<AnalyticsSummary>>(
      `/analytics/summary/${userId}`
    );
    return extractData(response);
  },

  /**
   * Get completion chart data
   * Note: This endpoint might need to be implemented in the backend
   */
  async getCompletionChart(userId: string, days: number = 30): Promise<ChartData[]> {
    // This is a placeholder - implement when backend endpoint is ready
    const response = await apiClient.get<ApiResponse<ChartData[]>>(
      `/analytics/chart/${userId}?days=${days}`
    );
    return extractData(response);
  },

  /**
   * Get habit performance metrics
   */
  async getHabitMetrics(habitId: string) {
    // This is a placeholder for future RL insights
    const response = await apiClient.get(`/analytics/metrics/${habitId}`);
    return response.data;
  },
};
