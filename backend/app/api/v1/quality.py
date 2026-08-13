"""Crop quality assessment API router."""
import os
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from app.api.deps import CurrentUser, DBSession
from app.agents.quality_agent import QualityGradingAgent
from app.config.settings import get_settings
from app.models.models import Farmer, UserRole
from sqlalchemy import select

router = APIRouter(prefix="/quality", tags=["quality"])
settings = get_settings()


@router.post("/assess")
async def assess_quality(
    current_user: CurrentUser,
    db: DBSession,
    crop_name: str = Form(...),
    file: UploadFile = File(...),
):
    """
    Upload a crop image for AI-assisted quality grading.
    ⚠️ Result is advisory only — not laboratory-certified.
    """
    # Validate content type
    if file.content_type not in settings.allowed_image_types_list:
        raise HTTPException(400, f"File type {file.content_type} not allowed.")

    # Validate file size
    content = await file.read()
    size_mb = len(content) / (1024 * 1024)
    if size_mb > settings.MAX_UPLOAD_SIZE_MB:
        raise HTTPException(400, f"File size {size_mb:.1f}MB exceeds limit.")

    # Save to upload directory
    upload_dir = Path(settings.LOCAL_UPLOAD_DIR) / "quality"
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_id = uuid.uuid4()
    ext = Path(file.filename or "image.jpg").suffix or ".jpg"
    save_path = upload_dir / f"{file_id}{ext}"
    with open(save_path, "wb") as f:
        f.write(content)

    # Get farmer profile
    farmer_id = None
    if current_user.role == UserRole.FARMER:
        result = await db.execute(select(Farmer).where(Farmer.user_id == current_user.id))
        farmer = result.scalar_one_or_none()
        if farmer:
            farmer_id = farmer.id

    agent = QualityGradingAgent()
    assessment = await agent.classify_quality(
        file_path=str(save_path),
        crop_name=crop_name,
        farmer_id=farmer_id,
    )
    return assessment
