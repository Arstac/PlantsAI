import { Plant } from '@/types'
import { PlantCard } from '@/components/PlantCard'

interface PlantGridProps {
  plants: Plant[]
  onSelectPlant: (plantId: string) => void
}

export function PlantGrid({ plants, onSelectPlant }: PlantGridProps) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {plants.map(plant => (
        <PlantCard
          key={plant.id}
          plant={plant}
          onClick={() => onSelectPlant(plant.id)}
        />
      ))}
    </div>
  )
}
