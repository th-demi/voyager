'use client'

import { useParams } from 'next/navigation'
import { useQuery } from '@tanstack/react-query'

import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { TripHeader } from '@/components/trip/trip-header'
import { ItineraryView } from '@/components/trip/itinerary-view'
import { MapView } from '@/components/trip/map-view'
import { OptimizationPanel } from '@/components/trip/optimization-panel'
import { RealtimeStatus } from '@/components/trip/realtime-status'
import { useTripStore } from '@/store/trip-store'
import { tripApi } from '@/lib/api/trips'

export default function TripPage() {
  const params = useParams()
  const tripId = params.id as string
  const setCurrentTrip = useTripStore((state) => state.setCurrentTrip)

  const { data: trip, isLoading } = useQuery({
    queryKey: ['trip', tripId],
    queryFn: () => tripApi.getById(tripId),
    onSuccess: (data) => setCurrentTrip(data),
  })

  if (isLoading) {
    return <TripSkeleton />
  }

  if (!trip) {
    return <div>Trip not found</div>
  }

  return (
    <div className="flex h-[calc(100vh-3.5rem)] flex-col">
      <TripHeader trip={trip} />
      
      <Tabs defaultValue="itinerary" className="flex-1">
        <TabsList className="mx-6">
          <TabsTrigger value="itinerary">Itinerary</TabsTrigger>
          <TabsTrigger value="map">Map</TabsTrigger>
          <TabsTrigger value="optimize">Optimize</TabsTrigger>
          <TabsTrigger value="realtime">Real-time</TabsTrigger>
        </TabsList>
        
        <TabsContent value="itinerary" className="flex-1 p-6">
          <ItineraryView tripId={tripId} />
        </TabsContent>
        
        <TabsContent value="map" className="flex-1">
          <MapView tripId={tripId} />
        </TabsContent>
        
        <TabsContent value="optimize" className="flex-1 p-6">
          <OptimizationPanel tripId={tripId} />
        </TabsContent>
        
        <TabsContent value="realtime" className="flex-1 p-6">
          <RealtimeStatus tripId={tripId} />
        </TabsContent>
      </Tabs>
    </div>
  )
}

function TripSkeleton() {
  return (
    <div className="flex h-full items-center justify-center">
      <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent" />
    </div>
  )
}