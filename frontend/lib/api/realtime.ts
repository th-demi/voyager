import { apiClient } from './client'

export const realtimeApi = {
  getStatus: async (tripId: string) => {
    const { data } = await apiClient.get(`/api/v1/realtime/trip/${tripId}/status`)
    return data
  },

  updateLocation: async (tripId: string, location: any) => {
    const { data } = await apiClient.post(
      `/api/v1/realtime/trip/${tripId}/location`,
      location
    )
    return data
  },

  getWeather: async (tripId: string) => {
    const { data } = await apiClient.get(`/api/v1/realtime/trip/${tripId}/weather`)
    return data
  },
}