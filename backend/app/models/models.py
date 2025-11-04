from sqlalchemy import (
    Column, Integer, String, Text, Float, Boolean,
    DateTime, ForeignKey, JSON, Enum as SQLEnum
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum

from app.core.database import Base


class DiagnosticStatus(str, enum.Enum):
    """Status of a diagnostic task"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class User(Base):
    """User model for authentication"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    language = Column(String(5), default="es")  # es, en, fr

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    plants = relationship("Plant", back_populates="owner", cascade="all, delete-orphan")


class Plant(Base):
    """Plant model - represents a user's plant"""
    __tablename__ = "plants"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    species = Column(String(255), nullable=True)
    notes = Column(Text, nullable=True)
    image_url = Column(String(500), nullable=True)  # Optional plant photo

    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    owner = relationship("User", back_populates="plants")
    diagnostics = relationship("Diagnostic", back_populates="plant", cascade="all, delete-orphan")


class Diagnostic(Base):
    """Diagnostic model - represents a plant health diagnostic"""
    __tablename__ = "diagnostics"

    id = Column(Integer, primary_key=True, index=True)

    # Foreign keys
    plant_id = Column(Integer, ForeignKey("plants.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    # User input
    user_description = Column(Text, nullable=False)  # User's observation text

    # Task status
    status = Column(SQLEnum(DiagnosticStatus), default=DiagnosticStatus.PENDING, nullable=False)
    celery_task_id = Column(String(255), nullable=True, index=True)  # Celery task ID

    # AI Response - Structured data
    diagnosis = Column(Text, nullable=True)  # Main diagnosis
    causes = Column(JSON, nullable=True)  # List of possible causes
    treatments = Column(JSON, nullable=True)  # List of treatments
    observations = Column(JSON, nullable=True)  # Observations object
    confidence = Column(Float, nullable=True)  # 0.0 to 1.0
    needs_review = Column(Boolean, default=False)
    language = Column(String(5), nullable=True)  # Language of response

    # Raw AI output (for debugging/audit)
    raw_output = Column(JSON, nullable=True)

    # Error handling
    error_message = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    plant = relationship("Plant", back_populates="diagnostics")
    user = relationship("User")
    images = relationship("DiagnosticImage", back_populates="diagnostic", cascade="all, delete-orphan")


class DiagnosticImage(Base):
    """Images associated with a diagnostic"""
    __tablename__ = "diagnostic_images"

    id = Column(Integer, primary_key=True, index=True)
    diagnostic_id = Column(Integer, ForeignKey("diagnostics.id", ondelete="CASCADE"), nullable=False)

    # Image storage
    image_url = Column(String(500), nullable=False)  # URL in DigitalOcean Spaces
    original_filename = Column(String(255), nullable=True)
    file_size = Column(Integer, nullable=True)  # Size in bytes

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    diagnostic = relationship("Diagnostic", back_populates="images")
