import { ActivitySlot } from '@/types'
import { Card, CardContent } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Clock, MapPin, DollarSign, CloudRain } from 'lucide-react'

interface ActivityCardProps {
  slot: ActivitySlot
}

export function ActivityCard({ slot }: ActivityCardProps) {
  const typeColors = {
    activity: 'bg-blue-500',
    transport: 'bg-orange-500',
    meal: 'bg-green-500',
    free_time: 'bg-gray-500',
  }

  return (
    <Card className="group transition-shadow hover:shadow-md">
      <CardContent className="p-4">
        <div className="flex items-start justify-between">
          <div className="flex gap-4">
            <div className="flex flex-col items-center">
              <span className="text-sm font-semibold">{slot.start_time}</span>
              <div className="my-1 h-8 w-px bg-border" />
              <span className="text-xs text-muted-foreground">{slot.end_time}</span>
            </div>
            
            <div>
              <div className="flex items-center gap-2">
                <h4 className="font-semibold">{slot.name}</h4>
                <Badge 
                  variant="secondary" 
                  className={typeColors[slot.type as keyof typeof typeColors]}
                >
                  {slot.type}
                </Badge>
                {slot.weather_dependent && (
                  <CloudRain className="h-4 w-4 text-blue-500" />
                )}
              </div>
              
              <div className="mt-2 flex flex-wrap gap-3 text-sm text-muted-foreground">
                <span className="flex items-center gap-1">
                  <Clock className="h-3 w-3" />
                  {slot.duration_minutes} min
                </span>
                {slot.location && (
                  <span className="flex items-center gap-1">
                    <MapPin className="h-3 w-3" />
                    {slot.location.address || 'Location'}
                  </span>
                )}
                {slot.cost > 0 && (
                  <span className="flex items-center gap-1">
                    <DollarSign className="h-3 w-3" />
                    ${slot.cost}
                  </span>
                )}
              </div>
              
              {slot.notes && (
                <p className="mt-2 text-sm text-muted-foreground">{slot.notes}</p>
              )}
            </div>
          </div>
          
          <div className="opacity-0 transition-opacity group-hover:opacity-100">
            {/* Action buttons */}
          </div>
        </div>
      </CardContent>
    </Card>
  )
}