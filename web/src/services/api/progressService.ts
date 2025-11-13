import type { ApiResponse, HabitProgress, ProgressCreate, ProgressLog } from '@/types';
import { apiClient, extractData } from './client';

export const progressService = {
  /**
   * Log progress for a habit
   */
  async logProgress(data: ProgressCreate): Promise<ProgressLog> {
    const response = await apiClient.post<ApiResponse<ProgressLog>>('/progress', data);
    return extractData(response);
  },

  /**
   * Get progress logs for a specific habit
   */
  async getHabitProgress(habitId: string, limit: number = 30): Promise<HabitProgress> {
    const response = await apiClient.get<ApiResponse<HabitProgress>>(
      `/progress/habit/${habitId}?limit=${limit}`
    );
    return extractData(response);
  },

  /**
   * Get all progress logs for the authenticated user
   */
  async getAll(skip: number = 0, limit: number = 30): Promise<ProgressLog[]> {
    const response = await apiClient.get<ApiResponse<ProgressLog[]>>(
      `/progress?skip=${skip}&limit=${limit}`
    );
    return extractData(response);
  },

  /**
   * Get a specific progress log by ID
   */
  async getById(logId: string): Promise<ProgressLog> {
    const response = await apiClient.get<ApiResponse<ProgressLog>>(`/progress/${logId}`);
    return extractData(response);
  },

  /**
   * Update a progress log
   */
  async update(logId: string, data: Partial<ProgressCreate>): Promise<ProgressLog> {
    const response = await apiClient.put<ApiResponse<ProgressLog>>(`/progress/${logId}`, data);
    return extractData(response);
  },

  /**
   * Delete a progress log
   */
  async delete(logId: string): Promise<void> {
    await apiClient.delete(`/progress/${logId}`);
  },
};
