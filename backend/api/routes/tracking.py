"""
SENTINEL — Tracking API Routes
Multi-object tracking with lifecycle management.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from db.database import get_db
from db.models import Track, TrackState
from api.schemas.detection import TrackInfo, TrackList
from uuid import UUID
from datetime import datetime, timedelta

router = APIRouter()


@router.get("/", response_model=TrackList)
async def list_tracks(
    status: str = Query(None),
    limit: int = Query(100, le=500),
    db: AsyncSession = Depends(get_db),
):
    """List all tracks with optional status filter."""
    query = select(Track).order_by(Track.last_seen.desc())
    if status:
        query = query.where(Track.status == status)
    query = query.limit(limit)

    result = await db.execute(query)
    tracks = result.scalars().all()

    active_count = sum(1 for t in tracks if t.status in ("confirmed", "tentative"))

    return TrackList(
        total=len(tracks),
        active=active_count,
        tracks=[TrackInfo(
            id=t.id, track_label=t.track_label, status=t.status,
            class_name=t.class_name, first_seen=t.first_seen,
            last_seen=t.last_seen, total_detections=t.total_detections,
            last_velocity=t.last_velocity or {"vx": 0, "vy": 0},
            threat_score=t.threat_score or 0,
        ) for t in tracks],
    )


@router.get("/{track_id}", response_model=TrackInfo)
async def get_track(track_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get track details by ID."""
    result = await db.execute(select(Track).where(Track.id == track_id))
    track = result.scalar_one_or_none()
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    return TrackInfo(
        id=track.id, track_label=track.track_label, status=track.status,
        class_name=track.class_name, first_seen=track.first_seen,
        last_seen=track.last_seen, total_detections=track.total_detections,
        last_velocity=track.last_velocity or {"vx": 0, "vy": 0},
        threat_score=track.threat_score or 0,
    )


@router.get("/{track_id}/history")
async def get_track_history(
    track_id: UUID,
    hours: float = Query(1.0, description="Hours of history"),
    db: AsyncSession = Depends(get_db),
):
    """Get track state history for trajectory display."""
    since = datetime.utcnow() - timedelta(hours=hours)
    result = await db.execute(
        select(TrackState)
        .where(TrackState.track_id == track_id)
        .where(TrackState.time >= since)
        .order_by(TrackState.time)
    )
    states = result.scalars().all()
    return {
        "track_id": str(track_id),
        "state_count": len(states),
        "states": [{
            "time": s.time.isoformat(),
            "heading": s.heading,
            "speed": s.speed,
            "confidence": s.confidence,
            "sensor_modality": s.sensor_modality,
        } for s in states],
    }


@router.get("/active/summary")
async def active_tracks_summary(db: AsyncSession = Depends(get_db)):
    """Get summary statistics for active tracks."""
    result = await db.execute(
        select(
            Track.status,
            func.count(Track.id),
        ).group_by(Track.status)
    )
    status_counts = {row[0]: row[1] for row in result.all()}

    result2 = await db.execute(
        select(
            Track.class_name,
            func.count(Track.id),
        ).where(Track.status.in_(["confirmed", "tentative"]))
        .group_by(Track.class_name)
    )
    class_counts = {row[0] or "unknown": row[1] for row in result2.all()}

    return {
        "status_breakdown": status_counts,
        "class_breakdown": class_counts,
        "total_active": sum(v for k, v in status_counts.items() if k in ("confirmed", "tentative")),
    }
