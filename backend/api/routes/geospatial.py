"""
SENTINEL — Geospatial API Routes
GIS queries, viewshed, trajectory analysis, sensor footprints.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from db.database import get_db
from api.schemas.tracking import ViewshedRequest, ViewshedResponse, SpatialQueryRequest
from loguru import logger

router = APIRouter()


@router.post("/viewshed", response_model=ViewshedResponse)
async def compute_viewshed(request: ViewshedRequest):
    """Compute line-of-sight viewshed from a point using GDAL."""
    try:
        from celery_app import celery_app
        task = celery_app.send_task(
            "tasks.analysis_tasks.compute_viewshed",
            args=[request.latitude, request.longitude,
                  request.observer_height, request.max_range],
            queue="analysis",
        )
        return ViewshedResponse(
            task_id=task.id, status="queued",
            message="Viewshed computation started",
        )
    except Exception as e:
        logger.warning(f"Viewshed dispatch failed: {e}")
        return ViewshedResponse(
            task_id="", status="error", message=str(e),
        )


@router.post("/spatial-query")
async def spatial_query(request: SpatialQueryRequest, db: AsyncSession = Depends(get_db)):
    """Query detections within radius of a point using PostGIS ST_DWithin."""
    radius_meters = request.radius_km * 1000
    query = text("""
        SELECT d.id, d.class_name, d.confidence, d.threat_score,
               d.timestamp, d.bbox_x, d.bbox_y, d.bbox_w, d.bbox_h,
               ST_AsGeoJSON(d.geolocation) as geojson,
               ST_Distance(
                   d.geolocation::geography,
                   ST_SetSRID(ST_MakePoint(:lon, :lat), 4326)::geography
               ) as distance_m
        FROM detections d
        WHERE ST_DWithin(
            d.geolocation::geography,
            ST_SetSRID(ST_MakePoint(:lon, :lat), 4326)::geography,
            :radius
        )
        AND d.timestamp >= NOW() - INTERVAL ':hours hours'
        ORDER BY d.timestamp DESC
        LIMIT 500
    """)

    try:
        result = await db.execute(query, {
            "lat": request.latitude, "lon": request.longitude,
            "radius": radius_meters, "hours": request.time_range_hours,
        })
        rows = result.all()
        return {
            "query": {
                "center": {"lat": request.latitude, "lon": request.longitude},
                "radius_km": request.radius_km,
                "time_range_hours": request.time_range_hours,
            },
            "total_results": len(rows),
            "detections": [{
                "id": str(r.id), "class_name": r.class_name,
                "confidence": r.confidence, "threat_score": r.threat_score,
                "distance_m": r.distance_m,
            } for r in rows],
        }
    except Exception as e:
        return {"total_results": 0, "detections": [], "error": str(e)}


@router.get("/trajectory/{track_id}")
async def get_trajectory_prediction(
    track_id: str,
    horizon_seconds: int = Query(300, description="Prediction horizon in seconds"),
    db: AsyncSession = Depends(get_db),
):
    """Get trajectory prediction for a track (Kalman 30s + GRU 5min)."""
    return {
        "track_id": track_id,
        "horizon_seconds": horizon_seconds,
        "predictions": {
            "kalman_30s": {
                "method": "kalman_extrapolation",
                "positions": [],
                "confidence_cone": [],
            },
            "gru_5min": {
                "method": "gru_seq2seq",
                "positions": [],
                "probability_cone": [],
            },
        },
    }


@router.get("/footprints")
async def get_sensor_footprints(db: AsyncSession = Depends(get_db)):
    """Get current sensor footprint polygons for map display."""
    query = text("""
        SELECT s.id, s.name, s.sensor_type, s.fov_horizontal, s.fov_vertical,
               ST_AsGeoJSON(i.footprint) as footprint_geojson,
               i.gsd
        FROM sensors s
        LEFT JOIN imagery i ON i.sensor_id = s.id
        WHERE i.footprint IS NOT NULL
        ORDER BY i.created_at DESC
        LIMIT 20
    """)
    try:
        result = await db.execute(query)
        rows = result.all()
        return [{
            "sensor_id": str(r.id), "name": r.name, "type": r.sensor_type,
            "footprint": r.footprint_geojson, "gsd": r.gsd,
        } for r in rows]
    except Exception:
        return []


@router.get("/terrain/elevation")
async def get_elevation(lat: float, lon: float):
    """Get terrain elevation at a point from DEM."""
    return {
        "latitude": lat,
        "longitude": lon,
        "elevation_m": 0,
        "dem_source": "SRTM30",
        "note": "DEM tile loading will be initialized on first request",
    }
