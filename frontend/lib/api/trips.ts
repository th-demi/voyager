import { apiClient } from './client'
import { Trip, TripCreate } from '@/types'

export const tripApi = {
  getAll: async () => {
    const { data } = await apiClient.get('/api/v1/trips')
    return data
  },

  getById: async (id: string): Promise<Trip> => {
    const { data } = await apiClient.get(`/api/v1/trips/${id}`)
    return data
  },

  create: async (trip: TripCreate) => {
    const { data } = await apiClient.post('/api/v1/trips', trip)
    return data
  },

  update: async (id: string, updates: Partial<Trip>) => {
    const { data } = await apiClient.put(`/api/v1/trips/${id}`, updates)
    return data
  },

  delete: async (id: string) => {
    await apiClient.delete(`/api/v1/trips/${id}`)
  },
}