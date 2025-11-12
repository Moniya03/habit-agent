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
  async getHabitProgress(habitId: string, limit: number = 30): Promise<HabitProgress> {
    const response = await apiClient.get<ApiResponse<HabitProgress>>(
      `/progress/${habitId}?limit=${limit}`
    );
    return extractData(response);
  },
};
