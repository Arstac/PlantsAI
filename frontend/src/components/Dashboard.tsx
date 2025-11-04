import { useState, useEffect } from 'react'
import { Plus } from '@phosphor-icons/react'
import { Button } from '@/components/ui/button'
import { Plant } from '@/types'
import { PlantGrid } from '@/components/PlantGrid'
import { AddPlantDialog } from '@/components/AddPlantDialog'
import { PlantDetailView } from '@/components/PlantDetailView'
import { plantService } from '@/lib/services'
import { toast } from 'sonner'

export function Dashboard() {
  const [plants, setPlants] = useState<Plant[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [isAddDialogOpen, setIsAddDialogOpen] = useState(false)
  const [selectedPlantId, setSelectedPlantId] = useState<string | null>(null)

  const selectedPlant = plants.find(p => p.id === selectedPlantId)

  // Load plants on mount
  useEffect(() => {
    loadPlants()
  }, [])

  const loadPlants = async () => {
    try {
      setIsLoading(true)
      const data = await plantService.getAll()
      setPlants(data)
    } catch (error) {
      toast.error('Failed to load plants')
      console.error('Error loading plants:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleAddPlant = (plant: Plant) => {
    setPlants(current => [...current, plant])
    setIsAddDialogOpen(false)
  }

  const handleDeletePlant = async (plantId: string) => {
    try {
      await plantService.delete(plantId)
      setPlants(current => current.filter(p => p.id !== plantId))
      setSelectedPlantId(null)
      toast.success('Plant deleted successfully')
    } catch (error) {
      toast.error('Failed to delete plant')
      console.error('Error deleting plant:', error)
    }
  }

  if (selectedPlant) {
    return (
      <PlantDetailView
        plant={selectedPlant}
        onBack={() => setSelectedPlantId(null)}
        onDelete={() => handleDeletePlant(selectedPlant.id)}
      />
    )
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-20">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto mb-4"></div>
          <p className="text-muted-foreground">Loading your plants...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold tracking-tight">Your Plants</h2>
          <p className="text-muted-foreground mt-1">Manage and diagnose your plant collection</p>
        </div>
        <Button onClick={() => setIsAddDialogOpen(true)} size="lg" className="gap-2">
          <Plus size={20} weight="bold" />
          Add Plant
        </Button>
      </div>

      {plants.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-20 text-center">
          <div className="w-20 h-20 rounded-full bg-muted flex items-center justify-center mb-6">
            <Plus size={40} className="text-muted-foreground" />
          </div>
          <h3 className="text-2xl font-semibold mb-2">No plants yet</h3>
          <p className="text-muted-foreground mb-6 max-w-md">
            Start your plant care journey by adding your first plant. Track health, diagnose issues, and watch your garden thrive.
          </p>
          <Button onClick={() => setIsAddDialogOpen(true)} size="lg" className="gap-2">
            <Plus size={20} weight="bold" />
            Add Your First Plant
          </Button>
        </div>
      ) : (
        <PlantGrid plants={plants} onSelectPlant={setSelectedPlantId} />
      )}

      <AddPlantDialog
        open={isAddDialogOpen}
        onOpenChange={setIsAddDialogOpen}
        onAdd={handleAddPlant}
      />
    </div>
  )
}
