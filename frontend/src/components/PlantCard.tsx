import { Plant } from '@/types'
import { Card } from '@/components/ui/card'
import { Leaf } from '@phosphor-icons/react'
import { motion } from 'framer-motion'

interface PlantCardProps {
  plant: Plant
  onClick: () => void
}

export function PlantCard({ plant, onClick }: PlantCardProps) {
  return (
    <motion.div
      whileHover={{ y: -4 }}
      transition={{ duration: 0.2 }}
    >
      <Card
        className="overflow-hidden cursor-pointer hover:shadow-lg transition-shadow"
        onClick={onClick}
      >
        <div className="aspect-video bg-muted relative overflow-hidden">
          {plant.photoUrl ? (
            <img
              src={plant.photoUrl}
              alt={plant.name}
              className="w-full h-full object-cover"
            />
          ) : (
            <div className="w-full h-full flex items-center justify-center">
              <Leaf size={48} weight="fill" className="text-muted-foreground opacity-50" />
            </div>
          )}
        </div>
        <div className="p-6">
          <h3 className="text-lg font-semibold mb-1">{plant.name}</h3>
          {plant.species && (
            <p className="text-sm text-muted-foreground italic mb-2">{plant.species}</p>
          )}
          {plant.notes && (
            <p className="text-sm text-muted-foreground line-clamp-2">{plant.notes}</p>
          )}
        </div>
      </Card>
    </motion.div>
  )
}
