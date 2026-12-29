"""
SENTINEL — Imagery API Routes
Upload, retrieve, and manage sensor imagery.
"""

from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from db.database import get_db
from db.models import Imagery
from api.schemas.imagery import ImageryUploadResponse, ImageryMetadata, ImageryList, QualityAssessment
from config import settings
from minio import Minio
from loguru import logger
from uuid import uuid4, UUID
from datetime import datetime
import io
import numpy as np

router = APIRouter()


def get_minio_client():
    return Minio(
        settings.MINIO_ENDPOINT,
        access_key=settings.MINIO_ACCESS_KEY,
        secret_key=settings.MINIO_SECRET_KEY,
        secure=settings.MINIO_SECURE,
    )


@router.post("/upload", response_model=ImageryUploadResponse)
async def upload_imagery(
    file: UploadFile = File(...),
    modality: str = Form("electro_optical"),
    sensor_id: str = Form(None),
    db: AsyncSession = Depends(get_db),
):
    """Upload a new sensor image to the platform."""
    image_id = uuid4()
    storage_path = f"{modality}/{image_id}/{file.filename}"

    # Upload to MinIO
    try:
        client = get_minio_client()
        content = await file.read()
        client.put_object(
            settings.MINIO_BUCKET_IMAGERY,
            storage_path,
            io.BytesIO(content),
            length=len(content),
            content_type=file.content_type or "image/tiff",
        )
    except Exception as e:
        logger.error(f"MinIO upload failed: {e}")
        raise HTTPException(status_code=500, detail=f"Storage upload failed: {str(e)}")

    # Compute basic image quality metrics
    quality_metrics = {}
    try:
        import cv2
        nparr = np.frombuffer(content, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_UNCHANGED)
        if img is not None:
            h, w = img.shape[:2]
            bands = img.shape[2] if len(img.shape) > 2 else 1
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if bands >= 3 else img
            quality_metrics = {
                "blur_index": float(cv2.Laplacian(gray, cv2.CV_64F).var()),
                "entropy": float(np.mean(-np.log2(np.clip(np.histogram(gray, 256)[0] / gray.size, 1e-10, 1)))),
                "mean_intensity": float(np.mean(gray)),
                "std_intensity": float(np.std(gray)),
            }
        else:
            h, w, bands = 0, 0, 0
    except Exception:
        h, w, bands = 0, 0, 0

    # Store metadata in database
    imagery = Imagery(
        id=image_id,
        sensor_id=sensor_id if sensor_id else None,
        filename=file.filename,
        storage_path=storage_path,
        modality=modality,
        width=w,
        height=h,
        bands=bands,
        quality_metrics=quality_metrics,
    )
    db.add(imagery)
    await db.flush()

    return ImageryUploadResponse(
        id=image_id,
        filename=file.filename,
        storage_path=storage_path,
        modality=modality,
        width=w,
        height=h,
        bands=bands,
        quality_metrics=quality_metrics,
        created_at=datetime.utcnow(),
    )


@router.get("/", response_model=ImageryList)
async def list_imagery(
    modality: str = Query(None),
    limit: int = Query(50, le=200),
    offset: int = Query(0),
    db: AsyncSession = Depends(get_db),
):
    """List all imagery with optional modality filter."""
    query = select(Imagery).order_by(Imagery.created_at.desc())
    if modality:
        query = query.where(Imagery.modality == modality)
    query = query.limit(limit).offset(offset)

    result = await db.execute(query)
    items = result.scalars().all()

    count_q = select(func.count(Imagery.id))
    if modality:
        count_q = count_q.where(Imagery.modality == modality)
    total = (await db.execute(count_q)).scalar()

    return ImageryList(
        total=total,
        items=[ImageryMetadata(
            id=img.id,
            sensor_id=img.sensor_id,
            filename=img.filename,
            modality=img.modality,
            acquisition_time=img.acquisition_time,
            gsd=img.gsd,
            width=img.width,
            height=img.height,
            bands=img.bands,
            bit_depth=img.bit_depth,
            radiometric_calibrated=img.radiometric_calibrated,
            georeferenced=img.georeferenced,
            quality_metrics=img.quality_metrics or {},
            created_at=img.created_at,
        ) for img in items],
    )


@router.get("/{image_id}", response_model=ImageryMetadata)
async def get_imagery(image_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get imagery metadata by ID."""
    result = await db.execute(select(Imagery).where(Imagery.id == image_id))
    img = result.scalar_one_or_none()
    if not img:
        raise HTTPException(status_code=404, detail="Image not found")
    return ImageryMetadata(
        id=img.id, sensor_id=img.sensor_id, filename=img.filename,
        modality=img.modality, acquisition_time=img.acquisition_time,
        gsd=img.gsd, width=img.width, height=img.height,
        bands=img.bands, bit_depth=img.bit_depth,
        radiometric_calibrated=img.radiometric_calibrated,
        georeferenced=img.georeferenced,
        quality_metrics=img.quality_metrics or {},
        created_at=img.created_at,
    )


@router.delete("/{image_id}")
async def delete_imagery(image_id: UUID, db: AsyncSession = Depends(get_db)):
    """Delete imagery and its storage object."""
    result = await db.execute(select(Imagery).where(Imagery.id == image_id))
    img = result.scalar_one_or_none()
    if not img:
        raise HTTPException(status_code=404, detail="Image not found")

    try:
        client = get_minio_client()
        client.remove_object(settings.MINIO_BUCKET_IMAGERY, img.storage_path)
    except Exception as e:
        logger.warning(f"MinIO delete failed: {e}")

    await db.delete(img)
    return {"status": "deleted", "image_id": str(image_id)}


@router.get("/{image_id}/quality", response_model=QualityAssessment)
async def assess_quality(image_id: UUID, db: AsyncSession = Depends(get_db)):
    """Run full image quality assessment."""
    result = await db.execute(select(Imagery).where(Imagery.id == image_id))
    img = result.scalar_one_or_none()
    if not img:
        raise HTTPException(status_code=404, detail="Image not found")

    metrics = img.quality_metrics or {}
    blur = metrics.get("blur_index", 0)
    snr = metrics.get("std_intensity", 0)

    overall = "high" if blur > 100 and snr > 30 else "medium" if blur > 50 else "low"

    return QualityAssessment(
        snr=snr,
        blur_index=blur,
        entropy=metrics.get("entropy", 0),
        overall_quality=overall,
    )
