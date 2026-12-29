"""
SENTINEL — Change Detection API Routes
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db.database import get_db
from db.models import ChangeEvent, AlertZone
from api.schemas.tracking import ChangeDetectionRequest, ChangeEventResponse
from uuid import UUID, uuid4
from datetime import datetime
from loguru import logger

router = APIRouter()


@router.post("/run")
async def run_change_detection(request: ChangeDetectionRequest, db: AsyncSession = Depends(get_db)):
    """Run change detection between two images."""
    try:
        from celery_app import celery_app
        task = celery_app.send_task(
            "tasks.analysis_tasks.run_change_detection",
            args=[str(request.pre_image_id), str(request.post_image_id),
                  request.threshold, request.method],
            queue="analysis",
        )
        return {"task_id": task.id, "status": "queued", "message": "Change detection processing started"}
    except Exception as e:
        logger.warning(f"Change detection dispatch failed: {e}")
        return {"status": "error", "message": str(e)}


@router.get("/events", response_model=list[ChangeEventResponse])
async def list_change_events(
    severity: str = Query(None),
    acknowledged: bool = Query(None),
    limit: int = Query(50, le=200),
    db: AsyncSession = Depends(get_db),
):
    """List change detection events."""
    query = select(ChangeEvent).order_by(ChangeEvent.detected_at.desc())
    if severity:
        query = query.where(ChangeEvent.severity == severity)
    if acknowledged is not None:
        query = query.where(ChangeEvent.acknowledged == acknowledged)
    query = query.limit(limit)

    result = await db.execute(query)
    events = result.scalars().all()
    return [ChangeEventResponse(
        id=e.id, change_type=e.change_type or "unknown",
        change_magnitude=e.change_magnitude or 0,
        centroid={"lat": 0, "lon": 0},
        severity=e.severity, detected_at=e.detected_at,
    ) for e in events]


@router.post("/events/{event_id}/acknowledge")
async def acknowledge_event(event_id: UUID, analyst_id: str = "default", db: AsyncSession = Depends(get_db)):
    """Acknowledge a change detection event."""
    result = await db.execute(select(ChangeEvent).where(ChangeEvent.id == event_id))
    event = result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    event.acknowledged = True
    event.acknowledged_by = analyst_id
    event.acknowledged_at = datetime.utcnow()
    return {"status": "acknowledged", "event_id": str(event_id)}


# ─── Alert Zones ───
@router.post("/alert-zones")
async def create_alert_zone(
    name: str,
    boundary_geojson: dict,
    db: AsyncSession = Depends(get_db),
):
    """Create a geographic alert zone."""
    from shapely.geometry import shape
    from geoalchemy2.shape import from_shape
    geom = shape(boundary_geojson)
    zone = AlertZone(
        id=uuid4(), name=name,
        boundary=from_shape(geom, srid=4326),
    )
    db.add(zone)
    await db.flush()
    return {"id": str(zone.id), "name": name, "status": "active"}


@router.get("/alert-zones")
async def list_alert_zones(db: AsyncSession = Depends(get_db)):
    """List all alert zones."""
    result = await db.execute(select(AlertZone).where(AlertZone.active == True))
    zones = result.scalars().all()
    return [{"id": str(z.id), "name": z.name, "zone_type": z.zone_type,
             "active": z.active, "created_at": z.created_at.isoformat() if z.created_at else None}
            for z in zones]
