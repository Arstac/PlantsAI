from pydantic import BaseModel, Field, computed_field
from typing import Optional
from datetime import datetime


class PlantBase(BaseModel):
    """Base plant schema"""
    name: str = Field(..., min_length=1, max_length=255)
    species: Optional[str] = Field(None, max_length=255)
    notes: Optional[str] = None


class PlantCreate(PlantBase):
    """Schema for plant creation"""
    pass


class PlantUpdate(BaseModel):
    """Schema for plant update"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    species: Optional[str] = Field(None, max_length=255)
    notes: Optional[str] = None
    image_url: Optional[str] = None


class PlantInDB(PlantBase):
    """Schema for plant in database"""
    id: int
    user_id: int
    image_url: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class Plant(PlantInDB):
    """Public plant schema"""

    @computed_field
    @property
    def photo_url(self) -> Optional[str]:
        """Return image_url as photo_url for frontend compatibility"""
        return self.image_url


class PlantWithDiagnostics(Plant):
    """Plant schema with diagnostics count"""
    diagnostics_count: int = 0
