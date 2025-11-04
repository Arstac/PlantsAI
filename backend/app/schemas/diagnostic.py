from pydantic import BaseModel, Field, computed_field
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.models import DiagnosticStatus


class DiagnosticImageBase(BaseModel):
    """Base schema for diagnostic image"""
    image_url: str


class DiagnosticImageCreate(BaseModel):
    """Schema for creating diagnostic image (used internally)"""
    image_url: str
    original_filename: Optional[str] = None
    file_size: Optional[int] = None


class DiagnosticImage(DiagnosticImageBase):
    """Public diagnostic image schema"""
    id: int
    original_filename: Optional[str] = None
    file_size: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True


class DiagnosticCreate(BaseModel):
    """Schema for creating a diagnostic request"""
    plant_id: int
    user_description: str = Field(..., min_length=10)


class DiagnosticResponse(BaseModel):
    """Response when creating a diagnostic"""
    id: int
    plant_id: int
    status: DiagnosticStatus
    celery_task_id: Optional[str] = None
    user_description: str
    created_at: datetime

    class Config:
        from_attributes = True


class DiagnosticObservations(BaseModel):
    """Observations from AI analysis"""
    description: str
    symptoms: Optional[List[str]] = []


class DiagnosticResult(BaseModel):
    """Structured diagnostic result from AI"""
    plant_name: Optional[str] = None
    diagnosis: str
    causes: Optional[List[str]] = []
    treatments: Optional[List[str]] = []
    observations: Optional[DiagnosticObservations] = None
    confidence: float = Field(..., ge=0.0, le=1.0)
    needs_review: Optional[bool] = False
    language: str = Field(..., pattern="^(es|en|fr)$")


class DiagnosticDetail(BaseModel):
    """Complete diagnostic details"""
    id: int
    plant_id: int
    user_id: int
    user_description: str
    status: DiagnosticStatus

    # AI Results
    diagnosis: Optional[str] = None
    causes: Optional[List[str]] = None
    treatments: Optional[List[str]] = None
    observations: Optional[Dict[str, Any]] = None
    confidence: Optional[float] = None
    needs_review: Optional[bool] = None
    language: Optional[str] = None

    # Images
    images: List[DiagnosticImage] = []

    # Error handling
    error_message: Optional[str] = None

    # Timestamps
    created_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True

    @computed_field
    @property
    def image_urls(self) -> List[str]:
        """Extract image URLs from images for frontend compatibility"""
        return [img.image_url for img in self.images]


class DiagnosticList(BaseModel):
    """List of diagnostics with pagination"""
    total: int
    diagnostics: List[DiagnosticDetail]


class TaskStatus(BaseModel):
    """Celery task status response"""
    task_id: str
    status: str
    result: Optional[Any] = None
    error: Optional[str] = None
