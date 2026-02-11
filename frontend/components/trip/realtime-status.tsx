'use client'

import { useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { realtimeApi } from '@/lib/api/realtime'
import { useWebSocket } from '@/hooks/use-websocket'
import { Cloud, Navigation, Users, AlertTriangle } from 'lucide-react'

interface RealtimeStatusProps {
  tripId: string
}

export function RealtimeStatus({ tripId }: RealtimeStatusProps) {
  const { data: status, refetch } = useQuery({
    queryKey: ['realtime', tripId],
    queryFn: () => realtimeApi.getStatus(tripId),
    refetchInterval: 60000, // Refetch every minute
  })

  const { lastMessage } = useWebSocket(`ws://localhost:8000/api/v1/ws/trip/${tripId}`)

  useEffect(() => {
    if (lastMessage) {
      const data = JSON.parse(lastMessage.data)
      if (data.type === 'disruption_alert') {
        refetch()
      }
    }
  }, [lastMessage, refetch])

  return (
    <div className="space-y-6">
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Weather</CardTitle>
            <Cloud className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {status?.weather?.current?.temp || '--'}°C
            </div>
            <p className="text-xs text-muted-foreground">
              {status?.weather?.current?.weather || 'Loading...'}
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Transit</CardTitle>
            <Navigation className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {status?.transit?.status || 'Normal'}
            </div>
            <p className="text-xs text-muted-foreground">
              {status?.transit?.delays?.length || 0} delays
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Crowd Levels</CardTitle>
            <Users className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {status?.crowd_levels?.length || 0}
            </div>
            <p className="text-xs text-muted-foreground">
              Activities monitored
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Alerts</CardTitle>
            <AlertTriangle className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {status?.active_disruptions?.length || 0}
            </div>
            <p className="text-xs text-muted-foreground">
              Active disruptions
            </p>
          </CardContent>
        </Card>
      </div>

      {status?.active_disruptions?.length > 0 && (
        <Card className="border-destructive">
          <CardHeader>
            <CardTitle className="text-destructive">Active Disruptions</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            {status.active_disruptions.map((disruption: any, idx: number) => (
              <div key={idx} className="flex items-start gap-4">
                <Badge variant="destructive">{disruption.severity}</Badge>
                <div>
                  <p className="font-medium">{disruption.type}</p>
                  <p className="text-sm text-muted-foreground">
                    {disruption.details}
                  </p>
                </div>
              </div>
            ))}
          </CardContent>
        </Card>
      )}
    </div>
  )
}