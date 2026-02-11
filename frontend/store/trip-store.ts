import { create } from 'zustand'
import { persist } from 'zustand/middleware'

import { Trip } from '@/types'

interface TripState {
  currentTrip: Trip | null
  setCurrentTrip: (trip: Trip | null) => void
  selectedDay: number
  setSelectedDay: (day: number) => void
  isOptimizing: boolean
  setIsOptimizing: (value: boolean) => void
  activeDisruptions: any[]
  setActiveDisruptions: (disruptions: any[]) => void
}

export const useTripStore = create<TripState>()(
  persist(
    (set) => ({
      currentTrip: null,
      setCurrentTrip: (trip) => set({ currentTrip: trip }),
      selectedDay: 1,
      setSelectedDay: (day) => set({ selectedDay: day }),
      isOptimizing: false,
      setIsOptimizing: (value) => set({ isOptimizing: value }),
      activeDisruptions: [],
      setActiveDisruptions: (disruptions) => set({ activeDisruptions: disruptions }),
    }),
    {
      name: 'trip-storage',
    }
  )
)