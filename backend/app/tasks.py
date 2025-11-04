from celery import Task
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List, Dict, Any

from app.core.celery_app import celery_app
from app.core.database import SessionLocal
from app.models.models import Diagnostic, DiagnosticStatus, DiagnosticImage
from app.services.openai_service import openai_service


class DatabaseTask(Task):
    """Base task class with database session"""
    _db: Session = None

    @property
    def db(self) -> Session:
        if self._db is None:
            self._db = SessionLocal()
        return self._db

    def after_return(self, *args, **kwargs):
        if self._db is not None:
            self._db.close()
            self._db = None


@celery_app.task(bind=True, base=DatabaseTask, name="app.tasks.process_diagnostic")
def process_diagnostic(self, diagnostic_id: int) -> Dict[str, Any]:
    """
    Process a plant diagnostic using OpenAI GPT-4o

    Args:
        diagnostic_id: ID of the diagnostic to process

    Returns:
        Result dictionary with status and data
    """
    db = self.db

    try:
        # Get diagnostic from database
        diagnostic = db.query(Diagnostic).filter(Diagnostic.id == diagnostic_id).first()

        if not diagnostic:
            return {"status": "error", "message": "Diagnostic not found"}

        # Update status to processing
        diagnostic.status = DiagnosticStatus.PROCESSING
        db.commit()

        # Get image URLs
        images = db.query(DiagnosticImage).filter(
            DiagnosticImage.diagnostic_id == diagnostic_id
        ).all()

        image_urls = [img.image_url for img in images]

        if not image_urls:
            raise Exception("No images found for diagnostic")

        # Get previous diagnostics for context (last 3)
        previous_diagnostics = db.query(Diagnostic).filter(
            Diagnostic.plant_id == diagnostic.plant_id,
            Diagnostic.id != diagnostic_id,
            Diagnostic.status == DiagnosticStatus.COMPLETED
        ).order_by(Diagnostic.created_at.desc()).limit(3).all()

        # Build previous context
        previous_context = []
        for prev_diag in previous_diagnostics:
            previous_context.append({
                "diagnosis": prev_diag.diagnosis,
                "created_at": prev_diag.created_at.isoformat() if prev_diag.created_at else None
            })

        # Get user's preferred language (from user or diagnostic)
        language = diagnostic.user.language if diagnostic.user else "es"

        # Call OpenAI service
        result = openai_service.analyze_plant(
            user_description=diagnostic.user_description,
            image_urls=image_urls,
            language=language,
            previous_diagnostics=previous_context if previous_context else None
        )

        # Extract metadata
        metadata = result.pop("_metadata", {})

        # Update diagnostic with results
        diagnostic.diagnosis = result.get("diagnosis")
        diagnostic.causes = result.get("causes", [])
        diagnostic.treatments = result.get("treatments", [])
        diagnostic.observations = result.get("observations", {})
        diagnostic.confidence = result.get("confidence", 0.0)
        diagnostic.needs_review = result.get("needs_review", False)
        diagnostic.language = result.get("language", language)
        diagnostic.raw_output = result
        diagnostic.status = DiagnosticStatus.COMPLETED
        diagnostic.completed_at = datetime.utcnow()

        db.commit()

        return {
            "status": "success",
            "diagnostic_id": diagnostic_id,
            "result": result,
            "metadata": metadata
        }

    except Exception as e:
        # Update diagnostic with error
        db.rollback()

        diagnostic = db.query(Diagnostic).filter(Diagnostic.id == diagnostic_id).first()
        if diagnostic:
            diagnostic.status = DiagnosticStatus.FAILED
            diagnostic.error_message = str(e)
            db.commit()

        return {
            "status": "error",
            "diagnostic_id": diagnostic_id,
            "message": str(e)
        }


@celery_app.task(name="app.tasks.cleanup_old_diagnostics")
def cleanup_old_diagnostics() -> Dict[str, Any]:
    """
    Cleanup diagnostics older than RETENTION_DAYS
    This task should be run periodically (e.g., daily)
    """
    from app.core.config import settings
    from datetime import timedelta

    db = SessionLocal()

    try:
        cutoff_date = datetime.utcnow() - timedelta(days=settings.RETENTION_DAYS)

        # Find old diagnostics
        old_diagnostics = db.query(Diagnostic).filter(
            Diagnostic.created_at < cutoff_date
        ).all()

        count = len(old_diagnostics)

        # Delete old diagnostics (cascade will delete images)
        for diagnostic in old_diagnostics:
            db.delete(diagnostic)

        db.commit()

        return {
            "status": "success",
            "deleted_count": count,
            "cutoff_date": cutoff_date.isoformat()
        }

    except Exception as e:
        db.rollback()
        return {
            "status": "error",
            "message": str(e)
        }
    finally:
        db.close()
