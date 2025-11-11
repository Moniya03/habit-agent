import type { ApiResponse, HabitProgress, ProgressCreate, ProgressLog } from '@/types';
import { apiClient, extractData } from './client';

export const progressService = {
  /**
   * Log progress for a habit
   */
  async logProgress(data: ProgressCreate): Promise<ProgressLog> {
    const response = await apiClient.post<ApiResponse<ProgressLog>>('/progress/log', data);
    return extractData(response);
  },

  /**
   * Get progress logs for a specific habit
   */
  async getHabitProgress(habitId: string): Promise<HabitProgress> {
    const response = await apiClient.get<ApiResponse<HabitProgress>>(`/progress/${habitId}`);
    return extractData(response);
  },

  /**
   * Get recent progress logs for a user
   */
  async getRecentLogs(userId: string, limit: number = 10): Promise<ProgressLog[]> {
    const response = await apiClient.get<ApiResponse<ProgressLog[]>>(
      `/progress/recent/${userId}?limit=${limit}`
    );
    return extractData(response);
  },

  /**
   * Get progress logs for a date range
   */
  async getLogsByDateRange(
    habitId: string,
    startDate: string,
    endDate: string
  ): Promise<ProgressLog[]> {
    const response = await apiClient.get<ApiResponse<ProgressLog[]>>(
      `/progress/${habitId}/range?start=${startDate}&end=${endDate}`
    );
    return extractData(response);
  },

  /**
   * Update a progress log
   */
  async updateLog(logId: string, data: Partial<ProgressCreate>): Promise<ProgressLog> {
    const response = await apiClient.put<ApiResponse<ProgressLog>>(`/progress/log/${logId}`, data);
    return extractData(response);
  },

  /**
   * Delete a progress log
   */
  async deleteLog(logId: string): Promise<void> {
    await apiClient.delete(`/progress/log/${logId}`);
  },
};
