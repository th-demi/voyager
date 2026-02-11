'use client'

import { useState } from 'react'
import { useMutation, useQuery } from '@tanstack/react-query'
import { Slider } from '@/components/ui/slider'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Label } from '@/components/ui/label'
import { RadioGroup, RadioGroupItem } from '@/components/ui/radio-group'
import { optimizationApi } from '@/lib/api/optimization'
import { toast } from 'sonner'
import { Loader2, Sparkles } from 'lucide-react'

interface OptimizationPanelProps {
  tripId: string
}

export function OptimizationPanel({ tripId }: OptimizationPanelProps) {
  const [weights, setWeights] = useState({
    cost: 20,
    experience: 35,
    time: 25,
    comfort: 15,
    novelty: 5,
  })

  const [objectives, setObjectives] = useState<string[]>(['experience', 'cost', 'time'])

  const { data: solutions, isLoading } = useQuery({
    queryKey: ['optimization', tripId],
    queryFn: () => optimizationApi.getSolutions(tripId),
  })

  const optimizeMutation = useMutation({
    mutationFn: () => optimizationApi.optimize(tripId, {
      objectives,
      weights: {
        cost: weights.cost / 100,
        experience: weights.experience / 100,
        time: weights.time / 100,
        comfort: weights.comfort / 100,
        novelty: weights.novelty / 100,
      }
    }),
    onSuccess: () => {
      toast.success('Optimization complete!')
    },
  })

  const totalWeight = Object.values(weights).reduce((a, b) => a + b, 0)

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>Optimization Preferences</CardTitle>
          <CardDescription>
            Adjust how we balance different aspects of your trip
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="space-y-4">
            <div>
              <div className="flex justify-between">
                <Label>Cost Efficiency ({weights.cost}%)</Label>
              </div>
              <Slider
                value={[weights.cost]}
                onValueChange={([v]) => setWeights(w => ({ ...w, cost: v }))}
                max={100}
                step={5}
              />
            </div>
            
            <div>
              <div className="flex justify-between">
                <Label>Experience Quality ({weights.experience}%)</Label>
              </div>
              <Slider
                value={[weights.experience]}
                onValueChange={([v]) => setWeights(w => ({ ...w, experience: v }))}
                max={100}
                step={5}
              />
            </div>
            
            <div>
              <div className="flex justify-between">
                <Label>Time Efficiency ({weights.time}%)</Label>
              </div>
              <Slider
                value={[weights.time]}
                onValueChange={([v]) => setWeights(w => ({ ...w, time: v }))}
                max={100}
                step={5}
              />
            </div>
            
            <div>
              <div className="flex justify-between">
                <Label>Comfort ({weights.comfort}%)</Label>
              </div>
              <Slider
                value={[weights.comfort]}
                onValueChange={([v]) => setWeights(w => ({ ...w, comfort: v }))}
                max={100}
                step={5}
              />
            </div>
          </div>

          {totalWeight !== 100 && (
            <p className="text-sm text-destructive">
              Weights must sum to 100% (currently {totalWeight}%)
            </p>
          )}

          <Button 
            onClick={() => optimizeMutation.mutate()}
            disabled={optimizeMutation.isPending || totalWeight !== 100}
            className="w-full"
          >
            {optimizeMutation.isPending ? (
              <Loader2 className="mr-2 h-4 w-4 animate-spin" />
            ) : (
              <Sparkles className="mr-2 h-4 w-4" />
            )}
            Optimize Itinerary
          </Button>
        </CardContent>
      </Card>

      {solutions && solutions.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Optimization Results</CardTitle>
            <CardDescription>
              Choose from Pareto-optimal solutions
            </CardDescription>
          </CardHeader>
          <CardContent>
            <RadioGroup defaultValue="0">
              {solutions.map((solution, idx) => (
                <div key={idx} className="flex items-center space-x-2">
                  <RadioGroupItem value={idx.toString()} id={`solution-${idx}`} />
                  <Label htmlFor={`solution-${idx}`}>
                    Solution {idx + 1}: ${solution.total_cost.toFixed(0)} • 
                    Experience: {solution.total_experience_score.toFixed(0)} •
                    Time: {(solution.total_time / 60).toFixed(1)}h
                  </Label>
                </div>
              ))}
            </RadioGroup>
          </CardContent>
        </Card>
      )}
    </div>
  )
}