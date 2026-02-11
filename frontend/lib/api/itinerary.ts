import { apiClient } from './client'

export const itineraryApi = {
  getByTripId: async (tripId: string) => {
    const { data } = await apiClient.get(`/api/v1/trips/${tripId}/itinerary`)
    return data
  },

  updateDay: async (dayId: string, schedule: any[]) => {
    const { data } = await apiClient.put(`/api/v1/itinerary/day/${dayId}/schedule`, {
      schedule,
    })
    return data
  },

  replan: async (tripId: string, request: any) => {
    const { data } = await apiClient.post(`/api/v1/itinerary/${tripId}/replan`, request)
    return data
  },
}