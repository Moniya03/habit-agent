import type { ApiResponse, Habit, HabitCreate, HabitDetail, HabitUpdate } from '@/types';
import { apiClient, extractData } from './client';

export const habitService = {
  /**
   * Create a new habit
   */
  async create(data: HabitCreate): Promise<Habit> {
    const response = await apiClient.post<ApiResponse<Habit>>('/habit/create', data);
    return extractData(response);
  },

  /**
   * Get all habits for a user
   */
  async getAll(userId: string): Promise<Habit[]> {
    const response = await apiClient.get<ApiResponse<Habit[]>>(`/habit/list/${userId}`);
    return extractData(response);
  },

  /**
   * Get a specific habit by ID
   */
  async getById(habitId: string): Promise<HabitDetail> {
    const response = await apiClient.get<ApiResponse<HabitDetail>>(`/habit/${habitId}`);
    return extractData(response);
  },

  /**
   * Update a habit
   */
  async update(habitId: string, data: HabitUpdate): Promise<Habit> {
    const response = await apiClient.put<ApiResponse<Habit>>(`/habit/${habitId}`, data);
    return extractData(response);
  },

  /**
   * Delete a habit
   */
  async delete(habitId: string): Promise<void> {
    await apiClient.delete(`/habit/${habitId}`);
  },

  /**
   * Get active habits for a user (filter client-side from getAll)
   */
  async getActive(userId: string): Promise<Habit[]> {
    const allHabits = await this.getAll(userId);
    return allHabits.filter(habit => habit.is_active);
  },
};
