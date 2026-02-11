'use client'

import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { format } from 'date-fns'
import { 
  DragDropContext, 
  Droppable, 
  Draggable,
  DropResult 
} from '@hello-pangea/dnd'

import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader } from '@/components/ui/card'
import { ScrollArea } from '@/components/ui/scroll-area'
import { ActivityCard } from './activity-card'
import { itineraryApi } from '@/lib/api/itinerary'
import { toast } from 'sonner'
import { Plus, Sparkles } from 'lucide-react'

interface ItineraryViewProps {
  tripId: string
}

export function ItineraryView({ tripId }: ItineraryViewProps) {
  const [activeDay, setActiveDay] = useState<number>(1)
  
  const { data: itinerary, isLoading } = useQuery({
    queryKey: ['itinerary', tripId],
    queryFn: () => itineraryApi.getByTripId(tripId),
  })

  const handleDragEnd = (result: DropResult) => {
    if (!result.destination) return
    
    // Reorder activities
    toast.success('Schedule updated')
  }

  const handleOptimize = () => {
    toast.info('Optimizing your itinerary...')
  }

  if (isLoading) {
    return <div>Loading itinerary...</div>
  }

  return (
    <div className="flex h-full gap-6">
      {/* Days sidebar */}
      <div className="w-64 shrink-0">
        <div className="mb-4 flex items-center justify-between">
          <h3 className="font-semibold">Days</h3>
          <Button variant="ghost" size="sm" onClick={handleOptimize}>
            <Sparkles className="mr-2 h-4 w-4" />
            Optimize
          </Button>
        </div>
        <ScrollArea className="h-[calc(100vh-300px)]">
          <div className="space-y-2">
            {itinerary?.days.map((day) => (
              <Button
                key={day.day_number}
                variant={activeDay === day.day_number ? 'default' : 'ghost'}
                className="w-full justify-start"
                onClick={() => setActiveDay(day.day_number)}
              >
                <div className="flex flex-col items-start">
                  <span className="text-sm font-medium">Day {day.day_number}</span>
                  <span className="text-xs text-muted-foreground">
                    {format(new Date(day.date), 'MMM d')}
                  </span>
                </div>
              </Button>
            ))}
          </div>
        </ScrollArea>
      </div>

      {/* Day detail */}
      <div className="flex-1">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between">
            <div>
              <h3 className="text-lg font-semibold">Day {activeDay}</h3>
              <p className="text-sm text-muted-foreground">
                {itinerary?.days[activeDay - 1]?.schedule.length || 0} activities
              </p>
            </div>
            <Button size="sm">
              <Plus className="mr-2 h-4 w-4" />
              Add Activity
            </Button>
          </CardHeader>
          <CardContent>
            <DragDropContext onDragEnd={handleDragEnd}>
              <Droppable droppableId="activities">
                {(provided) => (
                  <div
                    {...provided.droppableProps}
                    ref={provided.innerRef}
                    className="space-y-3"
                  >
                    {itinerary?.days[activeDay - 1]?.schedule.map((slot, index) => (
                      <Draggable key={slot.id} draggableId={slot.id} index={index}>
                        {(provided) => (
                          <div
                            ref={provided.innerRef}
                            {...provided.draggableProps}
                            {...provided.dragHandleProps}
                          >
                            <ActivityCard slot={slot} />
                          </div>
                        )}
                      </Draggable>
                    ))}
                    {provided.placeholder}
                  </div>
                )}
              </Droppable>
            </DragDropContext>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}