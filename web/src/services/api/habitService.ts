import type { ApiResponse, Habit, HabitCreate, HabitDetail, HabitUpdate } from '@/types';
import { apiClient, extractData } from './client';

export const habitService = {
  /**
   * Create a new habit
   */
  async create(data: HabitCreate): Promise<Habit> {
    const response = await apiClient.post<ApiResponse<Habit>>('/habits', data);
    return extractData(response);
  },

  /**
   * Get all habits for the authenticated user
   */
  async getAll(): Promise<Habit[]> {
    const response = await apiClient.get<ApiResponse<Habit[]>>(`/habits`);
    return extractData(response);
  },

  /**
   * Get a specific habit by ID
   */
  async getById(habitId: string): Promise<HabitDetail> {
    const response = await apiClient.get<ApiResponse<HabitDetail>>(`/habits/${habitId}`);
    return extractData(response);
  },

  /**
   * Update a habit
   */
  async update(habitId: string, data: HabitUpdate): Promise<Habit> {
    const response = await apiClient.put<ApiResponse<Habit>>(`/habits/${habitId}`, data);
    return extractData(response);
  },

  /**
   * Delete a habit
   */
  async delete(habitId: string): Promise<void> {
    await apiClient.delete(`/habits/${habitId}`);
  },

  /**
   * Get active habits for the authenticated user (filter client-side from getAll)
   */
  async getActive(): Promise<Habit[]> {
    const allHabits = await this.getAll();
    return allHabits.filter(habit => habit.is_active);
  },
};
