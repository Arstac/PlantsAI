import { useState, useEffect } from 'react'
import { ArrowLeft, Activity, Clock, Trash, Leaf } from '@phosphor-icons/react'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { Plant, Diagnostic } from '@/types'
import { NewDiagnosticDialog } from '@/components/NewDiagnosticDialog'
import { DiagnosticCard } from '@/components/DiagnosticCard'
import { DiagnosticDetailDialog } from '@/components/DiagnosticDetailDialog'
import { diagnosticService } from '@/lib/services'
import { toast } from 'sonner'

interface PlantDetailViewProps {
  plant: Plant
  onBack: () => void
  onDelete: () => void
}

export function PlantDetailView({ plant, onBack, onDelete }: PlantDetailViewProps) {
  const [diagnostics, setDiagnostics] = useState<Diagnostic[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [isNewDiagnosticOpen, setIsNewDiagnosticOpen] = useState(false)
  const [selectedDiagnosticId, setSelectedDiagnosticId] = useState<string | null>(null)
  const [view, setView] = useState<'overview' | 'history'>('overview')

  // Load diagnostics on mount
  useEffect(() => {
    loadDiagnostics()
  }, [plant.id])

  const loadDiagnostics = async () => {
    try {
      setIsLoading(true)
      const data = await diagnosticService.getByPlantId(plant.id)
      setDiagnostics(data)
    } catch (error) {
      toast.error('Failed to load diagnostics')
      console.error('Error loading diagnostics:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const sortedDiagnostics = [...diagnostics].sort(
    (a, b) => new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime()
  )

  const selectedDiagnostic = sortedDiagnostics.find(d => d.id === selectedDiagnosticId)

  const handleAddDiagnostic = (diagnostic: Diagnostic) => {
    setDiagnostics(current => [...current, diagnostic])
    setIsNewDiagnosticOpen(false)
  }

  const handleDeletePlant = () => {
    if (confirm(`Are you sure you want to delete ${plant.name}? This will also delete all diagnostic history.`)) {
      onDelete()
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <Button variant="ghost" onClick={onBack} className="gap-2">
          <ArrowLeft size={20} />
          Back to Dashboard
        </Button>
        <Button variant="destructive" onClick={handleDeletePlant} className="gap-2">
          <Trash size={20} />
          Delete Plant
        </Button>
      </div>

      <Card className="overflow-hidden">
        <div className="grid md:grid-cols-[300px,1fr] gap-6">
          <div className="aspect-square bg-muted relative overflow-hidden">
            {plant.photoUrl ? (
              <img
                src={plant.photoUrl}
                alt={plant.name}
                className="w-full h-full object-cover"
              />
            ) : (
              <div className="w-full h-full flex items-center justify-center">
                <Leaf size={80} weight="fill" className="text-muted-foreground opacity-30" />
              </div>
            )}
          </div>
          <div className="p-6 flex flex-col justify-between">
            <div>
              <h1 className="text-3xl font-bold mb-2">{plant.name}</h1>
              {plant.species && (
                <p className="text-lg text-muted-foreground italic mb-4">{plant.species}</p>
              )}
              {plant.notes && (
                <p className="text-muted-foreground">{plant.notes}</p>
              )}
            </div>
            <div className="flex gap-3 mt-6">
              <Button
                size="lg"
                onClick={() => setIsNewDiagnosticOpen(true)}
                className="gap-2 flex-1"
              >
                <Activity size={20} weight="bold" />
                New Diagnosis
              </Button>
              <Button
                size="lg"
                variant="outline"
                onClick={() => setView(view === 'overview' ? 'history' : 'overview')}
                className="gap-2"
              >
                <Clock size={20} />
                {view === 'overview' ? 'View History' : 'Overview'}
              </Button>
            </div>
          </div>
        </div>
      </Card>

      {view === 'history' && (
        <div className="space-y-4">
          <h2 className="text-2xl font-semibold">Diagnostic History</h2>
          {sortedDiagnostics.length === 0 ? (
            <Card className="p-12 text-center">
              <Activity size={48} className="text-muted-foreground opacity-50 mx-auto mb-4" />
              <h3 className="text-xl font-semibold mb-2">No diagnostics yet</h3>
              <p className="text-muted-foreground mb-6">
                Start tracking your plant's health by creating your first diagnosis
              </p>
              <Button onClick={() => setIsNewDiagnosticOpen(true)} className="gap-2">
                <Activity size={20} weight="bold" />
                Create First Diagnosis
              </Button>
            </Card>
          ) : (
            <div className="space-y-4">
              {sortedDiagnostics.map(diagnostic => (
                <DiagnosticCard
                  key={diagnostic.id}
                  diagnostic={diagnostic}
                  onClick={() => setSelectedDiagnosticId(diagnostic.id)}
                />
              ))}
            </div>
          )}
        </div>
      )}

      {view === 'overview' && sortedDiagnostics.length > 0 && (
        <div className="space-y-4">
          <h2 className="text-2xl font-semibold">Latest Diagnosis</h2>
          <DiagnosticCard
            diagnostic={sortedDiagnostics[0]}
            onClick={() => setSelectedDiagnosticId(sortedDiagnostics[0].id)}
          />
        </div>
      )}

      <NewDiagnosticDialog
        open={isNewDiagnosticOpen}
        onOpenChange={setIsNewDiagnosticOpen}
        plant={plant}
        onAdd={handleAddDiagnostic}
      />

      {selectedDiagnostic && (
        <DiagnosticDetailDialog
          diagnostic={selectedDiagnostic}
          open={!!selectedDiagnosticId}
          onOpenChange={(open) => !open && setSelectedDiagnosticId(null)}
        />
      )}
    </div>
  )
}
