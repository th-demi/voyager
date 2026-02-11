'use client'

import { Trip } from '@/types'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu'
import { MoreHorizontal, Share, Download, Settings } from 'lucide-react'

interface TripHeaderProps {
  trip: Trip
}

export function TripHeader({ trip }: TripHeaderProps) {
  const statusColors = {
    planning: 'bg-yellow-500',
    booked: 'bg-blue-500',
    active: 'bg-green-500',
    completed: 'bg-gray-500',
  }

  return (
    <div className="flex items-center justify-between border-b px-6 py-4">
      <div>
        <div className="flex items-center gap-3">
          <h1 className="text-2xl font-bold">{trip.title}</h1>
          <Badge className={statusColors[trip.status as keyof typeof statusColors]}>
            {trip.status}
          </Badge>
        </div>
        <p className="text-sm text-muted-foreground">
          {trip.destination?.name} • {trip.start_date} to {trip.end_date}
        </p>
      </div>
      
      <div className="flex items-center gap-2">
        <Button variant="outline" size="sm">
          <Share className="mr-2 h-4 w-4" />
          Share
        </Button>
        <Button variant="outline" size="sm">
          <Download className="mr-2 h-4 w-4" />
          Export
        </Button>
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button variant="ghost" size="sm">
              <MoreHorizontal className="h-4 w-4" />
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end">
            <DropdownMenuItem>
              <Settings className="mr-2 h-4 w-4" />
              Settings
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
    </div>
  )
}