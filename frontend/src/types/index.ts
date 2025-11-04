export interface Plant {
  id: string;
  name: string;
  species?: string;
  notes?: string;
  photoUrl?: string;
  createdAt: string;
}

export interface DiagnosticObservations {
  description: string;
  symptoms?: string[];
}

export interface Diagnostic {
  id: string;
  plantId: string;
  plantName: string;
  diagnosis: string;
  causes?: string[];
  treatments?: string[];
  observations: DiagnosticObservations;
  confidence: number;
  needsReview?: boolean;
  language: 'es' | 'en' | 'fr';
  status: 'pending' | 'completed' | 'failed';
  imageUrls: string[];
  userDescription: string;
  createdAt: string;
  rawOutput?: string;
}

export interface NewDiagnosticRequest {
  plantId: string;
  userDescription: string;
  images: File[];
}
