from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.models import User, Plant, Diagnostic
from app.schemas.plant import Plant as PlantSchema, PlantCreate, PlantUpdate, PlantWithDiagnostics
from app.services.storage import storage_service

router = APIRouter(prefix="/api/plants", tags=["Plants"])


@router.post("/", response_model=PlantSchema, status_code=status.HTTP_201_CREATED)
async def create_plant(
    plant_data: PlantCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new plant for the current user"""

    db_plant = Plant(
        name=plant_data.name,
        species=plant_data.species,
        notes=plant_data.notes,
        user_id=current_user.id
    )

    db.add(db_plant)
    db.commit()
    db.refresh(db_plant)

    return db_plant


@router.get("/", response_model=List[PlantWithDiagnostics])
async def list_plants(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List all plants for the current user"""

    plants = db.query(Plant).filter(Plant.user_id == current_user.id).all()

    # Add diagnostics count to each plant
    result = []
    for plant in plants:
        plant_dict = PlantSchema.from_orm(plant).dict()
        diagnostics_count = db.query(Diagnostic).filter(
            Diagnostic.plant_id == plant.id
        ).count()
        plant_dict['diagnostics_count'] = diagnostics_count
        result.append(plant_dict)

    return result


@router.get("/{plant_id}", response_model=PlantSchema)
async def get_plant(
    plant_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific plant by ID"""

    plant = db.query(Plant).filter(
        Plant.id == plant_id,
        Plant.user_id == current_user.id
    ).first()

    if not plant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plant not found"
        )

    return plant


@router.put("/{plant_id}", response_model=PlantSchema)
async def update_plant(
    plant_id: int,
    plant_data: PlantUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update a plant"""

    plant = db.query(Plant).filter(
        Plant.id == plant_id,
        Plant.user_id == current_user.id
    ).first()

    if not plant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plant not found"
        )

    # Update fields if provided
    if plant_data.name is not None:
        plant.name = plant_data.name
    if plant_data.species is not None:
        plant.species = plant_data.species
    if plant_data.notes is not None:
        plant.notes = plant_data.notes
    if plant_data.image_url is not None:
        plant.image_url = plant_data.image_url

    db.commit()
    db.refresh(plant)

    return plant


@router.delete("/{plant_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_plant(
    plant_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a plant"""

    plant = db.query(Plant).filter(
        Plant.id == plant_id,
        Plant.user_id == current_user.id
    ).first()

    if not plant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plant not found"
        )

    db.delete(plant)
    db.commit()

    return None


@router.post("/{plant_id}/image", response_model=PlantSchema)
async def upload_plant_image(
    plant_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Upload an image for a plant"""

    plant = db.query(Plant).filter(
        Plant.id == plant_id,
        Plant.user_id == current_user.id
    ).first()

    if not plant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plant not found"
        )

    # Read file content
    file_content = await file.read()

    # Validate image
    is_valid, error_msg = storage_service.validate_image(file_content)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_msg
        )

    # Upload to storage
    image_url = storage_service.upload_image(
        file_content=file_content,
        original_filename=file.filename,
        user_id=current_user.id,
        content_type=file.content_type
    )

    if not image_url:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload image"
        )

    # Update plant with image URL
    plant.image_url = image_url
    db.commit()
    db.refresh(plant)

    return plant
