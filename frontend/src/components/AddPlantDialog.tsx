import { useState } from 'react'
import { Dialog, DialogContent, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import { Plant } from '@/types'
import { ImageUpload } from '@/components/ImageUpload'
import { plantService } from '@/lib/services'
import { toast } from 'sonner'

interface AddPlantDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  onAdd: (plant: Plant) => void
}

export function AddPlantDialog({ open, onOpenChange, onAdd }: AddPlantDialogProps) {
  const [name, setName] = useState('')
  const [species, setSpecies] = useState('')
  const [notes, setNotes] = useState('')
  const [photo, setPhoto] = useState<File | null>(null)
  const [isLoading, setIsLoading] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!name.trim()) return

    try {
      setIsLoading(true)
      const newPlant = await plantService.create({
        name: name.trim(),
        species: species.trim() || undefined,
        notes: notes.trim() || undefined,
        photo: photo || undefined,
      })

      onAdd(newPlant)
      setName('')
      setSpecies('')
      setNotes('')
      setPhoto(null)
      toast.success('Plant added successfully')
    } catch (error) {
      toast.error('Failed to add plant')
      console.error('Error adding plant:', error)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>Add New Plant</DialogTitle>
        </DialogHeader>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="name">Plant Name *</Label>
            <Input
              id="name"
              value={name}
              onChange={e => setName(e.target.value)}
              placeholder="e.g., My Monstera"
              required
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor="species">Species (Optional)</Label>
            <Input
              id="species"
              value={species}
              onChange={e => setSpecies(e.target.value)}
              placeholder="e.g., Monstera deliciosa"
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor="notes">Notes (Optional)</Label>
            <Textarea
              id="notes"
              value={notes}
              onChange={e => setNotes(e.target.value)}
              placeholder="Any additional information about your plant..."
              rows={3}
            />
          </div>

          <div className="space-y-2">
            <Label>Photo (Optional)</Label>
            <ImageUpload
              images={photo ? [photo] : []}
              onChange={files => setPhoto(files[0] || null)}
              maxImages={1}
            />
          </div>

          <div className="flex justify-end gap-3 pt-4">
            <Button
              type="button"
              variant="outline"
              onClick={() => onOpenChange(false)}
              disabled={isLoading}
            >
              Cancel
            </Button>
            <Button type="submit" disabled={!name.trim() || isLoading}>
              {isLoading ? 'Adding...' : 'Add Plant'}
            </Button>
          </div>
        </form>
      </DialogContent>
    </Dialog>
  )
}
