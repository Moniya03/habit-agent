/**
 * Authentication API service
 */

import type { AuthResponse, LoginRequest, SignupRequest, User } from '@/types';
import { client } from './client';

export const authService = {
  /**
   * Sign up a new user
   */
  async signup(data: SignupRequest): Promise<User> {
    const response = await client.post<AuthResponse>('/auth/signup', data);
    return response.data.data;
  },

  /**
   * Login with username and password
   */
  async login(data: LoginRequest): Promise<User> {
    const response = await client.post<AuthResponse>('/auth/login', data);
    return response.data.data;
  },

  /**
   * Logout the current user
   */
  async logout(): Promise<void> {
    await client.post('/auth/logout');
  },

  /**
   * Get current authenticated user
   */
  async getMe(): Promise<User> {
    const response = await client.get<AuthResponse>('/auth/me');
    return response.data.data;
  },

  /**
   * Refresh access token
   */
  async refreshToken(refreshToken: string): Promise<void> {
    await client.post('/auth/refresh', { refresh_token: refreshToken });
  },
};

