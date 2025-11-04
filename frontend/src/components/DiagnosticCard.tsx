import { Diagnostic } from '@/types'
import { Card } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { Clock, Warning } from '@phosphor-icons/react'
import { motion } from 'framer-motion'

interface DiagnosticCardProps {
  diagnostic: Diagnostic
  onClick: () => void
}

export function DiagnosticCard({ diagnostic, onClick }: DiagnosticCardProps) {
  const confidencePercent = Math.round(diagnostic.confidence * 100)
  const isLowConfidence = diagnostic.confidence < 0.5

  const formatDate = (dateString: string) => {
    const date = new Date(dateString)
    return new Intl.DateTimeFormat('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: 'numeric',
      minute: '2-digit'
    }).format(date)
  }

  return (
    <motion.div
      whileHover={{ y: -2 }}
      transition={{ duration: 0.2 }}
    >
      <Card
        className="p-6 cursor-pointer hover:shadow-md transition-shadow"
        onClick={onClick}
      >
        <div className="space-y-4">
          <div className="flex items-start justify-between gap-4">
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2 mb-2">
                <Clock size={16} className="text-muted-foreground flex-shrink-0" />
                <span className="text-sm text-muted-foreground">{formatDate(diagnostic.createdAt)}</span>
                {diagnostic.status === 'pending' && (
                  <Badge variant="secondary">Processing</Badge>
                )}
                {isLowConfidence && (
                  <Badge variant="destructive" className="gap-1">
                    <Warning size={14} weight="fill" />
                    Low Confidence
                  </Badge>
                )}
              </div>
              <h3 className="text-lg font-semibold mb-2 line-clamp-2">{diagnostic.diagnosis}</h3>
              <p className="text-sm text-muted-foreground line-clamp-2">
                {diagnostic.observations.description}
              </p>
            </div>
            {diagnostic.imageUrls.length > 0 && (
              <div className="w-20 h-20 rounded-lg overflow-hidden bg-muted flex-shrink-0">
                <img
                  src={diagnostic.imageUrls[0]}
                  alt="Diagnostic"
                  className="w-full h-full object-cover"
                />
              </div>
            )}
          </div>

          <div className="space-y-2">
            <div className="flex items-center justify-between text-sm">
              <span className="text-muted-foreground">Confidence</span>
              <span className="font-medium">{confidencePercent}%</span>
            </div>
            <Progress value={confidencePercent} className="h-2" />
          </div>

          {diagnostic.treatments && diagnostic.treatments.length > 0 && (
            <div className="pt-2 border-t border-border">
              <p className="text-sm text-muted-foreground">
                {diagnostic.treatments.length} treatment recommendation{diagnostic.treatments.length !== 1 ? 's' : ''}
              </p>
            </div>
          )}
        </div>
      </Card>
    </motion.div>
  )
}
