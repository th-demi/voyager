import { apiClient } from './client'
import { User } from '@/types'

export interface LoginResponse {
  access_token: string
  token_type: string
  expires_in: number
  user: User
}

export const authApi = {
  login: async (email: string, password: string): Promise<LoginResponse> => {
    const formData = new URLSearchParams()
    formData.append('username', email)
    formData.append('password', password)
    
    const { data } = await apiClient.post('/api/v1/auth/login', formData, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
    })
    return data
  },

  register: async (email: string, password: string, fullName: string): Promise<LoginResponse> => {
    const { data } = await apiClient.post('/api/v1/auth/register', {
      email,
      password,
      full_name: fullName,
    })
    return data
  },

  getMe: async (): Promise<User> => {
    const { data } = await apiClient.get('/api/v1/auth/me')
    return data
  },
}