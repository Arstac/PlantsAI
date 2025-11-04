import { api } from './api';
import { Plant, Diagnostic } from '@/types';

// API Response types
interface LoginResponse {
  access_token: string;
  token_type: string;
}

interface RegisterRequest {
  username: string;
  email: string;
  password: string;
  full_name?: string;
  language?: string;
}

interface DiagnosticResponse {
  id: string;
  plant_id: string;
  diagnosis: string;
  causes: string[];
  treatments: string[];
  observations: {
    description: string;
    symptoms: string[];
  };
  confidence: number;
  needs_review: boolean;
  language: string;
  status: string;
  image_urls: string[];
  user_description: string;
  created_at: string;
  raw_output?: string;
}

interface PlantResponse {
  id: string;
  name: string;
  species?: string;
  notes?: string;
  photo_url?: string;
  created_at: string;
}

// Transform backend response to frontend types
function transformPlant(plant: PlantResponse): Plant {
  return {
    id: plant.id,
    name: plant.name,
    species: plant.species,
    notes: plant.notes,
    photoUrl: plant.photo_url,
    createdAt: plant.created_at,
  };
}

function transformDiagnostic(diagnostic: DiagnosticResponse, plantName: string): Diagnostic {
  return {
    id: diagnostic.id,
    plantId: diagnostic.plant_id,
    plantName,
    diagnosis: diagnostic.diagnosis || '',
    causes: diagnostic.causes || [],
    treatments: diagnostic.treatments || [],
    observations: diagnostic.observations ? {
      description: diagnostic.observations.description || '',
      symptoms: diagnostic.observations.symptoms || [],
    } : {
      description: '',
      symptoms: [],
    },
    confidence: diagnostic.confidence || 0,
    needsReview: diagnostic.needs_review || false,
    language: diagnostic.language as 'es' | 'en' | 'fr',
    status: diagnostic.status as 'pending' | 'completed' | 'failed',
    imageUrls: diagnostic.image_urls || [],
    userDescription: diagnostic.user_description || '',
    createdAt: diagnostic.created_at,
    rawOutput: diagnostic.raw_output,
  };
}

// Auth Services
export const authService = {
  async login(email: string, password: string): Promise<LoginResponse> {
    const formData = new URLSearchParams();
    formData.append('username', email);
    formData.append('password', password);

    const response = await fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/api/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
      body: formData,
    });

    if (!response.ok) {
      throw new Error('Login failed');
    }

    const data = await response.json();
    localStorage.setItem('auth_token', data.access_token);
    return data;
  },

  async register(data: RegisterRequest): Promise<LoginResponse> {
    // Register the user (returns user data, not token)
    await api.post('/api/auth/register', data);

    // Now login with the same credentials to get the token
    return await this.login(data.email, data.password);
  },

  logout() {
    localStorage.removeItem('auth_token');
  },

  isAuthenticated(): boolean {
    return !!localStorage.getItem('auth_token');
  },
};

// Plant Services
export const plantService = {
  async getAll(): Promise<Plant[]> {
    const plants = await api.get<PlantResponse[]>('/api/plants/');
    return plants.map(transformPlant);
  },

  async getById(id: string): Promise<Plant> {
    const plant = await api.get<PlantResponse>(`/api/plants/${id}/`);
    return transformPlant(plant);
  },

  async create(data: { name: string; species?: string; notes?: string; photo?: File }): Promise<Plant> {
    // First, create the plant with JSON data
    const plant = await api.post<PlantResponse>('/api/plants/', {
      name: data.name,
      species: data.species,
      notes: data.notes,
    });

    // If there's a photo, upload it separately
    if (data.photo) {
      const formData = new FormData();
      formData.append('file', data.photo);

      const updatedPlant = await api.formData<PlantResponse>(
        `/api/plants/${plant.id}/image`,
        formData
      );
      return transformPlant(updatedPlant);
    }

    return transformPlant(plant);
  },

  async update(id: string, data: { name?: string; species?: string; notes?: string }): Promise<Plant> {
    const plant = await api.put<PlantResponse>(`/api/plants/${id}/`, data);
    return transformPlant(plant);
  },

  async delete(id: string): Promise<void> {
    await api.delete(`/api/plants/${id}/`);
  },
};

// Diagnostic Services
export const diagnosticService = {
  async getByPlantId(plantId: string): Promise<Diagnostic[]> {
    const diagnostics = await api.get<DiagnosticResponse[]>(`/api/diagnostics/plant/${plantId}/diagnostics`);
    const plant = await plantService.getById(plantId);
    return diagnostics.map(d => transformDiagnostic(d, plant.name));
  },

  async getById(id: string): Promise<Diagnostic> {
    const diagnostic = await api.get<DiagnosticResponse>(`/api/diagnostics/${id}/`);
    const plant = await plantService.getById(diagnostic.plant_id);
    return transformDiagnostic(diagnostic, plant.name);
  },

  async create(data: {
    plantId: string;
    userDescription: string;
    images: File[];
    language?: string;
  }): Promise<Diagnostic> {
    const formData = new FormData();
    formData.append('plant_id', data.plantId);
    formData.append('user_description', data.userDescription);
    if (data.language) formData.append('language', data.language);

    data.images.forEach((image, index) => {
      formData.append('images', image);
    });

    const diagnostic = await api.formData<DiagnosticResponse>('/api/diagnostics/', formData);
    const plant = await plantService.getById(diagnostic.plant_id);
    return transformDiagnostic(diagnostic, plant.name);
  },

  async delete(id: string): Promise<void> {
    await api.delete(`/api/diagnostics/${id}/`);
  },
};
