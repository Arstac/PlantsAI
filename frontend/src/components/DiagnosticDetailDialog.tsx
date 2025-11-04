import { Dialog, DialogContent, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Card } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Separator } from '@/components/ui/separator'
import { Diagnostic } from '@/types'
import { Warning, Check, Info } from '@phosphor-icons/react'

interface DiagnosticDetailDialogProps {
  diagnostic: Diagnostic
  open: boolean
  onOpenChange: (open: boolean) => void
}

export function DiagnosticDetailDialog({ diagnostic, open, onOpenChange }: DiagnosticDetailDialogProps) {
  const confidencePercent = Math.round(diagnostic.confidence * 100)
  const isLowConfidence = diagnostic.confidence < 0.5

  const formatDate = (dateString: string) => {
    const date = new Date(dateString)
    return new Intl.DateTimeFormat('en-US', {
      month: 'long',
      day: 'numeric',
      year: 'numeric',
      hour: 'numeric',
      minute: '2-digit'
    }).format(date)
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-3xl max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle className="text-2xl">{diagnostic.plantName}</DialogTitle>
          <p className="text-sm text-muted-foreground">{formatDate(diagnostic.createdAt)}</p>
        </DialogHeader>

        {isLowConfidence && (
          <Alert variant="destructive">
            <Warning size={20} weight="fill" />
            <AlertDescription>
              This diagnosis has low confidence ({confidencePercent}%). Consider consulting a plant expert for confirmation.
            </AlertDescription>
          </Alert>
        )}

        {diagnostic.imageUrls.length > 0 && (
          <div className="grid grid-cols-3 gap-3">
            {diagnostic.imageUrls.map((url, index) => (
              <div key={index} className="aspect-square rounded-lg overflow-hidden bg-muted">
                <img
                  src={url}
                  alt={`Diagnostic image ${index + 1}`}
                  className="w-full h-full object-cover"
                />
              </div>
            ))}
          </div>
        )}

        <Tabs defaultValue="overview" className="w-full">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="causes">Causes</TabsTrigger>
            <TabsTrigger value="treatment">Treatment</TabsTrigger>
            <TabsTrigger value="observation">Details</TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-4 mt-4">
            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-3">Diagnosis</h3>
              <p className="text-foreground leading-relaxed">{diagnostic.diagnosis}</p>
            </Card>

            <Card className="p-6">
              <div className="space-y-4">
                <div>
                  <h3 className="text-lg font-semibold mb-3">Confidence Level</h3>
                  <div className="space-y-2">
                    <div className="flex items-center justify-between text-sm">
                      <span className="text-muted-foreground">AI Confidence</span>
                      <span className="font-semibold text-lg">{confidencePercent}%</span>
                    </div>
                    <Progress value={confidencePercent} className="h-3" />
                  </div>
                </div>

                {diagnostic.observations.symptoms && diagnostic.observations.symptoms.length > 0 && (
                  <>
                    <Separator />
                    <div>
                      <h3 className="text-lg font-semibold mb-3">Identified Symptoms</h3>
                      <ul className="space-y-2">
                        {diagnostic.observations.symptoms.map((symptom, index) => (
                          <li key={index} className="flex items-start gap-2">
                            <Check size={20} weight="bold" className="text-accent flex-shrink-0 mt-0.5" />
                            <span>{symptom}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  </>
                )}
              </div>
            </Card>
          </TabsContent>

          <TabsContent value="causes" className="space-y-4 mt-4">
            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-4">Possible Causes</h3>
              {diagnostic.causes && diagnostic.causes.length > 0 ? (
                <ul className="space-y-3">
                  {diagnostic.causes.map((cause, index) => (
                    <li key={index} className="flex items-start gap-3">
                      <div className="w-6 h-6 rounded-full bg-destructive/10 text-destructive flex items-center justify-center flex-shrink-0 mt-0.5 font-semibold text-sm">
                        {index + 1}
                      </div>
                      <span className="leading-relaxed">{cause}</span>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-muted-foreground">No specific causes identified</p>
              )}
            </Card>
          </TabsContent>

          <TabsContent value="treatment" className="space-y-4 mt-4">
            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-4">Treatment Recommendations</h3>
              {diagnostic.treatments && diagnostic.treatments.length > 0 ? (
                <ul className="space-y-4">
                  {diagnostic.treatments.map((treatment, index) => (
                    <li key={index} className="flex items-start gap-3">
                      <div className="w-6 h-6 rounded-full bg-accent/20 text-accent flex items-center justify-center flex-shrink-0 mt-0.5 font-semibold text-sm">
                        {index + 1}
                      </div>
                      <span className="leading-relaxed">{treatment}</span>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-muted-foreground">No specific treatments recommended</p>
              )}
            </Card>

            {isLowConfidence && (
              <Alert>
                <Info size={20} />
                <AlertDescription>
                  Due to lower confidence, consider these as preliminary suggestions and consult with a professional before treatment.
                </AlertDescription>
              </Alert>
            )}
          </TabsContent>

          <TabsContent value="observation" className="space-y-4 mt-4">
            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-3">Your Observation</h3>
              <p className="text-foreground leading-relaxed whitespace-pre-wrap">
                {diagnostic.observations.description}
              </p>
            </Card>

            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-4">Diagnostic Metadata</h3>
              <dl className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <dt className="text-muted-foreground mb-1">Status</dt>
                  <dd>
                    <Badge variant={diagnostic.status === 'completed' ? 'default' : 'secondary'}>
                      {diagnostic.status}
                    </Badge>
                  </dd>
                </div>
                <div>
                  <dt className="text-muted-foreground mb-1">Language</dt>
                  <dd className="font-medium uppercase">{diagnostic.language}</dd>
                </div>
                <div>
                  <dt className="text-muted-foreground mb-1">Images Analyzed</dt>
                  <dd className="font-medium">{diagnostic.imageUrls.length}</dd>
                </div>
                <div>
                  <dt className="text-muted-foreground mb-1">Needs Review</dt>
                  <dd className="font-medium">{diagnostic.needsReview ? 'Yes' : 'No'}</dd>
                </div>
              </dl>
            </Card>
          </TabsContent>
        </Tabs>
      </DialogContent>
    </Dialog>
  )
}
