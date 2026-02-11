export interface User {
  id: string
  email: string
  full_name: string
  is_active: boolean
  preferences: UserPreferences
  created_at: string
}

export interface UserPreferences {
  budget_level: string
  travel_styles: string[]
  activity_intensity: string
  preferred_transport: string[]
  accommodation_types: string[]
  dietary_restrictions: string[]
  accessibility_needs: string[]
  languages: string[]
  risk_tolerance: string
  planning_style: string
  social_preference: string
  pace_preference: string
}

export interface Trip {
  id: string
  user_id: string
  title: string
  description?: string
  status: 'planning' | 'booked' | 'active' | 'completed' | 'cancelled'
  start_date: string
  end_date: string
  timezone: string
  destination?: Destination
  constraints: TripConstraints
  optimization_weights: Record<string, number>
  days: ItineraryDay[]
  active_disruptions: any[]
  created_at: string
  updated_at: string
}

export interface TripCreate {
  title: string
  description?: string
  destination_id?: string
  destination_name?: string
  start_date: string
  end_date: string
  timezone?: string
  constraints?: TripConstraints
  optimization_weights?: Record<string, number>
}

export interface TripConstraints {
  budget_total?: number
  budget_daily?: number
  must_see: string[]
  avoid: string[]
  fixed_activities: any[]
  dietary_requirements: string[]
  accessibility_requirements: string[]
}

export interface Destination {
  id: string
  name: string
  country: string
  region?: string
  city?: string
  latitude: number
  longitude: number
  description?: string
  tags: string[]
  best_time_to_visit: any[]
}

export interface ItineraryDay {
  id: string
  trip_id: string
  day_number: number
  date: string
  start_time: string
  end_time: string
  energy_target: number
  meal_times: Record<string, string>
  schedule: ActivitySlot[]
  total_cost: number
  total_travel_time: number
  total_walking_distance: number
  backup_activities: any[]
}

export interface ActivitySlot {
  id: string
  activity_id?: string
  type: 'activity' | 'transport' | 'meal' | 'free_time'
  name: string
  start_time: string
  end_time: string
  duration_minutes: number
  status: 'planned' | 'confirmed' | 'completed' | 'cancelled'
  cost: number
  location?: {
    lat: number
    lng: number
    address?: string
  }
  booking_ref?: string
  notes?: string
  weather_dependent: boolean
}

export interface OptimizationSolution {
  rank: number
  total_cost: number
  total_experience_score: number
  total_time: number
  comfort_score: number
  novelty_score: number
  itinerary: any
  trade_offs: Record<string, number>
}