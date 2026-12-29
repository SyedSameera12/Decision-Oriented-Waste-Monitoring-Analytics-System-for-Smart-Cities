"""
SENTINEL — Detection API Routes
Object detection on fused imagery.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db.database import get_db
from db.models import Detection, Imagery
from api.schemas.detection import DetectionRequest, DetectionResponse, DetectionResult, BoundingBox
from uuid import UUID
from loguru import logger

router = APIRouter()


@router.post("/run", response_model=DetectionResponse)
async def run_detection(request: DetectionRequest, db: AsyncSession = Depends(get_db)):
    """Run object detection on an image."""
    result = await db.execute(select(Imagery).where(Imagery.id == request.image_id))
    img = result.scalar_one_or_none()
    if not img:
        raise HTTPException(status_code=404, detail="Image not found")

    # Dispatch to Celery or process inline
    try:
        from celery_app import celery_app
        celery_app.send_task(
            "tasks.detection_tasks.run_detection",
            args=[str(request.image_id), request.confidence_threshold, request.iou_threshold],
            queue="detection",
        )
        return DetectionResponse(
            image_id=request.image_id,
            model_version="yolov8x-sentinel-v1",
            total_detections=0,
            processing_time_ms=0,
            detections=[],
        )
    except Exception as e:
        logger.warning(f"Celery detection dispatch failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/image/{image_id}", response_model=list[DetectionResult])
async def get_detections_for_image(image_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get all detections for a specific image."""
    result = await db.execute(
        select(Detection).where(Detection.image_id == image_id).order_by(Detection.confidence.desc())
    )
    detections = result.scalars().all()
    return [DetectionResult(
        id=d.id, class_name=d.class_name, class_id=d.class_id or 0,
        confidence=d.confidence,
        conformal_interval=(d.conformal_lower, d.conformal_upper) if d.conformal_lower else None,
        bbox=BoundingBox(x=d.bbox_x, y=d.bbox_y, w=d.bbox_w, h=d.bbox_h),
        threat_score=d.threat_score,
    ) for d in detections]


@router.get("/recent")
async def get_recent_detections(
    limit: int = 50,
    class_name: str = None,
    min_confidence: float = 0.0,
    db: AsyncSession = Depends(get_db),
):
    """Get recent detections across all images."""
    query = select(Detection).order_by(Detection.timestamp.desc())
    if class_name:
        query = query.where(Detection.class_name == class_name)
    if min_confidence > 0:
        query = query.where(Detection.confidence >= min_confidence)
    query = query.limit(limit)

    result = await db.execute(query)
    detections = result.scalars().all()
    return [{
        "id": str(d.id), "class_name": d.class_name, "confidence": d.confidence,
        "threat_score": d.threat_score, "timestamp": d.timestamp.isoformat() if d.timestamp else None,
        "bbox": {"x": d.bbox_x, "y": d.bbox_y, "w": d.bbox_w, "h": d.bbox_h},
    } for d in detections]


@router.get("/classes")
async def get_detection_classes():
    """List all detection class labels."""
    return {
        "classes": [
            {"id": 0, "name": "wheeled_military_vehicle", "color": "#FF4444"},
            {"id": 1, "name": "tracked_military_vehicle", "color": "#FF6600"},
            {"id": 2, "name": "infantry_group", "color": "#FFAA00"},
            {"id": 3, "name": "artillery_emplacement", "color": "#FF0066"},
            {"id": 4, "name": "aircraft_on_ground", "color": "#CC00FF"},
            {"id": 5, "name": "maritime_vessel", "color": "#0066FF"},
            {"id": 6, "name": "civilian_vehicle", "color": "#00CC44"},
            {"id": 7, "name": "building", "color": "#888888"},
            {"id": 8, "name": "improvised_fortification", "color": "#AA4400"},
        ]
    }
