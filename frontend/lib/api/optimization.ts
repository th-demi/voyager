import { apiClient } from './client'

export const optimizationApi = {
  optimize: async (tripId: string, params: any) => {
    const { data } = await apiClient.post(`/api/v1/optimize/trip/${tripId}`, params)
    return data
  },

  getSolutions: async (tripId: string) => {
    const { data } = await apiClient.get(`/api/v1/optimize/trip/${tripId}/solutions`)
    return data
  },

  applySolution: async (tripId: string, solutionIndex: number) => {
    const { data } = await apiClient.post(
      `/api/v1/optimize/trip/${tripId}/apply/${solutionIndex}`
    )
    return data
  },
}