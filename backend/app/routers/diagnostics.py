from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from celery.result import AsyncResult

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.core.celery_app import celery_app
from app.models.models import User, Plant, Diagnostic, DiagnosticImage, DiagnosticStatus
from app.schemas.diagnostic import (
    DiagnosticCreate,
    DiagnosticResponse,
    DiagnosticDetail,
    DiagnosticList,
    TaskStatus
)
from app.services.storage import storage_service
from app.core.config import settings
import app.tasks  # Import tasks to register them

router = APIRouter(prefix="/api/diagnostics", tags=["Diagnostics"])


@router.post("/", response_model=DiagnosticResponse, status_code=status.HTTP_201_CREATED)
async def create_diagnostic(
    plant_id: int = Form(...),
    user_description: str = Form(...),
    images: List[UploadFile] = File(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Create a new diagnostic request with images

    - Uploads up to 3 images
    - Creates diagnostic record
    - Queues Celery task for AI processing
    """

    # Validate plant ownership
    plant = db.query(Plant).filter(
        Plant.id == plant_id,
        Plant.user_id == current_user.id
    ).first()

    if not plant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plant not found"
        )

    # Validate number of images
    if len(images) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one image is required"
        )

    if len(images) > settings.MAX_IMAGES_PER_DIAGNOSTIC:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Maximum {settings.MAX_IMAGES_PER_DIAGNOSTIC} images allowed"
        )

    # Validate description length
    if len(user_description) < 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Description must be at least 10 characters"
        )

    # Create diagnostic record
    diagnostic = Diagnostic(
        plant_id=plant_id,
        user_id=current_user.id,
        user_description=user_description,
        status=DiagnosticStatus.PENDING
    )

    db.add(diagnostic)
    db.commit()
    db.refresh(diagnostic)

    # Upload images
    uploaded_images = []
    for image_file in images:
        # Read file content
        file_content = await image_file.read()

        # Validate image
        is_valid, error_msg = storage_service.validate_image(file_content)
        if not is_valid:
            # Rollback diagnostic creation
            db.delete(diagnostic)
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid image '{image_file.filename}': {error_msg}"
            )

        # Upload to storage
        image_url = storage_service.upload_image(
            file_content=file_content,
            original_filename=image_file.filename,
            user_id=current_user.id,
            content_type=image_file.content_type
        )

        if not image_url:
            # Rollback
            db.delete(diagnostic)
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to upload image '{image_file.filename}'"
            )

        # Create image record
        diagnostic_image = DiagnosticImage(
            diagnostic_id=diagnostic.id,
            image_url=image_url,
            original_filename=image_file.filename,
            file_size=len(file_content)
        )
        db.add(diagnostic_image)
        uploaded_images.append(image_url)

    db.commit()

    # Queue Celery task for processing
    task = app.tasks.process_diagnostic.delay(diagnostic.id)

    # Update diagnostic with task ID
    diagnostic.celery_task_id = task.id
    db.commit()
    db.refresh(diagnostic)

    return diagnostic


@router.get("/{diagnostic_id}", response_model=DiagnosticDetail)
async def get_diagnostic(
    diagnostic_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get diagnostic details by ID"""

    diagnostic = db.query(Diagnostic).filter(
        Diagnostic.id == diagnostic_id,
        Diagnostic.user_id == current_user.id
    ).first()

    if not diagnostic:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Diagnostic not found"
        )

    return diagnostic


@router.get("/plant/{plant_id}/diagnostics", response_model=List[DiagnosticDetail])
async def list_plant_diagnostics(
    plant_id: int,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List all diagnostics for a specific plant"""

    # Validate plant ownership
    plant = db.query(Plant).filter(
        Plant.id == plant_id,
        Plant.user_id == current_user.id
    ).first()

    if not plant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plant not found"
        )

    diagnostics = db.query(Diagnostic).filter(
        Diagnostic.plant_id == plant_id
    ).order_by(Diagnostic.created_at.desc()).offset(skip).limit(limit).all()

    return diagnostics


@router.get("/task/{task_id}/status", response_model=TaskStatus)
async def get_task_status(
    task_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Get Celery task status by task ID"""

    task_result = AsyncResult(task_id, app=celery_app)

    response = {
        "task_id": task_id,
        "status": task_result.state
    }

    if task_result.ready():
        if task_result.successful():
            response["result"] = task_result.result
        else:
            response["error"] = str(task_result.result)

    return response


@router.delete("/{diagnostic_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_diagnostic(
    diagnostic_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a diagnostic"""

    diagnostic = db.query(Diagnostic).filter(
        Diagnostic.id == diagnostic_id,
        Diagnostic.user_id == current_user.id
    ).first()

    if not diagnostic:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Diagnostic not found"
        )

    # Delete associated images from storage
    for image in diagnostic.images:
        storage_service.delete_image(image.image_url)

    # Delete diagnostic (cascade will delete images from DB)
    db.delete(diagnostic)
    db.commit()

    return None
