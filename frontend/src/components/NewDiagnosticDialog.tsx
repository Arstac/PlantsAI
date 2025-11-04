import { useState } from 'react'
import { Dialog, DialogContent, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import { Button } from '@/components/ui/button'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import { Plant, Diagnostic } from '@/types'
import { ImageUpload } from '@/components/ImageUpload'
import { Activity } from '@phosphor-icons/react'
import { toast } from 'sonner'
import { diagnosticService } from '@/lib/services'

interface NewDiagnosticDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  plant: Plant
  onAdd: (diagnostic: Diagnostic) => void
}

export function NewDiagnosticDialog({ open, onOpenChange, plant, onAdd }: NewDiagnosticDialogProps) {
  const [userDescription, setUserDescription] = useState('')
  const [images, setImages] = useState<File[]>([])
  const [isProcessing, setIsProcessing] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!userDescription.trim() || images.length === 0) {
      toast.error('Please provide both images and a description')
      return
    }

    try {
      setIsProcessing(true)

      const diagnostic = await diagnosticService.create({
        plantId: plant.id,
        userDescription: userDescription.trim(),
        images,
        language: 'en',
      })

      onAdd(diagnostic)
      setUserDescription('')
      setImages([])
      onOpenChange(false)
      toast.success('Diagnosis completed successfully')
    } catch (error) {
      toast.error('Failed to create diagnosis. Please try again.')
      console.error('Error creating diagnostic:', error)
    } finally {
      setIsProcessing(false)
    }
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-2xl max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle>New Diagnosis for {plant.name}</DialogTitle>
        </DialogHeader>
        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="space-y-2">
            <Label htmlFor="description">What are you observing? *</Label>
            <Textarea
              id="description"
              value={userDescription}
              onChange={e => setUserDescription(e.target.value)}
              placeholder="Describe what you're seeing with your plant... (e.g., yellowing leaves, brown spots, wilting, etc.)"
              rows={4}
              required
            />
            <p className="text-xs text-muted-foreground">
              Be as detailed as possible to help our AI provide accurate diagnosis
            </p>
          </div>

          <div className="space-y-2">
            <Label>Upload Images (1-3 required) *</Label>
            <ImageUpload
              images={images}
              onChange={setImages}
              maxImages={3}
            />
            <p className="text-xs text-muted-foreground">
              Include clear photos of affected areas from different angles
            </p>
          </div>

          <div className="flex justify-end gap-3 pt-4">
            <Button
              type="button"
              variant="outline"
              onClick={() => onOpenChange(false)}
              disabled={isProcessing}
            >
              Cancel
            </Button>
            <Button
              type="submit"
              disabled={!userDescription.trim() || images.length === 0 || isProcessing}
              className="gap-2"
            >
              {isProcessing ? (
                <>Processing...</>
              ) : (
                <>
                  <Activity size={20} weight="bold" />
                  Diagnose
                </>
              )}
            </Button>
          </div>
        </form>
      </DialogContent>
    </Dialog>
  )
}
