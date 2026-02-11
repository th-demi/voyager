'use client'

import { useEffect, useState } from 'react'
import { MapContainer, TileLayer, Marker, Popup, Polyline } from 'react-leaflet'
import { Icon } from 'leaflet'
import { useQuery } from '@tanstack/react-query'
import 'leaflet/dist/leaflet.css'

import { itineraryApi } from '@/lib/api/itinerary'

// Fix for default markers
const defaultIcon = new Icon({
  iconUrl: '/marker-icon.png',
  iconSize: [25, 41],
  iconAnchor: [12, 41],
})

interface MapViewProps {
  tripId: string
}

export function MapView({ tripId }: MapViewProps) {
  const [mounted, setMounted] = useState(false)
  
  const { data: itinerary } = useQuery({
    queryKey: ['itinerary', tripId],
    queryFn: () => itineraryApi.getByTripId(tripId),
  })

  useEffect(() => {
    setMounted(true)
  }, [])

  if (!mounted) return null

  const activities = itinerary?.days.flatMap(d => d.schedule) || []
  const coordinates = activities
    .filter(a => a.location)
    .map(a => [a.location!.lat, a.location!.lng] as [number, number])

  const center = coordinates.length > 0 
    ? coordinates[0] 
    : [48.8566, 2.3522] // Default to Paris

  return (
    <div className="h-full w-full">
      <MapContainer
        center={center}
        zoom={13}
        scrollWheelZoom={false}
        className="h-full w-full"
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        
        {activities.map((activity, idx) => (
          activity.location && (
            <Marker
              key={activity.id}
              position={[activity.location.lat, activity.location.lng]}
              icon={defaultIcon}
            >
              <Popup>
                <div>
                  <h3 className="font-semibold">{activity.name}</h3>
                  <p className="text-sm">{activity.start_time}</p>
                </div>
              </Popup>
            </Marker>
          )
        ))}
        
        {coordinates.length > 1 && (
          <Polyline positions={coordinates} color="blue" />
        )}
      </MapContainer>
    </div>
  )
}