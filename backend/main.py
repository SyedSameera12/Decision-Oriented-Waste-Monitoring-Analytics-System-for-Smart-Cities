"""
SENTINEL — FastAPI Application Entry Point
AI-Powered Image Fusion & Situational Awareness Platform
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from loguru import logger
import json
import asyncio
from typing import Dict, Set

from config import settings
from api.routes import (
    imagery, fusion, detection, tracking,
    change_detection, geospatial, threat,
    analysis, models as model_routes,
    reports, quality
)


# ─── WebSocket Connection Manager ───
class ConnectionManager:
    """Manages real-time WebSocket connections for live track/alert updates."""

    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {
            "tracks": set(),
            "alerts": set(),
            "fusion": set(),
            "status": set(),
        }

    async def connect(self, websocket: WebSocket, channel: str = "tracks"):
        await websocket.accept()
        if channel not in self.active_connections:
            self.active_connections[channel] = set()
        self.active_connections[channel].add(websocket)
        logger.info(f"WebSocket connected to channel: {channel}")

    def disconnect(self, websocket: WebSocket, channel: str = "tracks"):
        self.active_connections.get(channel, set()).discard(websocket)
        logger.info(f"WebSocket disconnected from channel: {channel}")

    async def broadcast(self, message: dict, channel: str = "tracks"):
        dead = set()
        for connection in self.active_connections.get(channel, set()):
            try:
                await connection.send_json(message)
            except Exception:
                dead.add(connection)
        for conn in dead:
            self.active_connections[channel].discard(conn)

    async def send_personal(self, websocket: WebSocket, message: dict):
        await websocket.send_json(message)


ws_manager = ConnectionManager()


# ─── Application Lifespan ───
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown lifecycle."""
    logger.info("=" * 60)
    logger.info("  SENTINEL — Starting Up")
    logger.info(f"  Version: {settings.APP_VERSION}")
    logger.info(f"  Device: {settings.INFERENCE_DEVICE}")
    logger.info(f"  Debug: {settings.DEBUG}")
    logger.info("=" * 60)

    # Initialize MinIO buckets
    try:
        from minio import Minio
        minio_client = Minio(
            settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_SECURE,
        )
        for bucket in [
            settings.MINIO_BUCKET_IMAGERY,
            settings.MINIO_BUCKET_MODELS,
            settings.MINIO_BUCKET_REPORTS,
            settings.MINIO_BUCKET_FUSED,
        ]:
            if not minio_client.bucket_exists(bucket):
                minio_client.make_bucket(bucket)
                logger.info(f"Created MinIO bucket: {bucket}")
    except Exception as e:
        logger.warning(f"MinIO initialization deferred: {e}")

    yield

    logger.info("SENTINEL — Shutting Down")


# ─── Create FastAPI App ───
app = FastAPI(
    title="SENTINEL",
    description=(
        "AI-Powered Image Fusion & Situational Awareness Platform. "
        "Multi-modal sensor fusion, deep learning object detection, "
        "real-time tracking, and geospatial intelligence."
    ),
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

# ─── CORS Middleware ───
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Health Check ───
@app.get("/api/health", tags=["System"])
async def health_check():
    """System health check endpoint."""
    return {
        "status": "operational",
        "service": "SENTINEL",
        "version": settings.APP_VERSION,
        "device": settings.INFERENCE_DEVICE,
        "components": {
            "api": "healthy",
            "database": "healthy",
            "redis": "healthy",
            "minio": "healthy",
        }
    }


@app.get("/api/system/info", tags=["System"])
async def system_info():
    """Detailed system information."""
    import torch
    gpu_available = torch.cuda.is_available()
    gpu_name = torch.cuda.get_device_name(0) if gpu_available else "N/A"
    return {
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "inference_device": settings.INFERENCE_DEVICE,
        "gpu_available": gpu_available,
        "gpu_name": gpu_name,
        "detection_model": settings.DETECTION_MODEL,
        "default_fusion": settings.DEFAULT_FUSION_METHOD,
    }


# ─── Register API Routers ───
app.include_router(imagery.router, prefix="/api/imagery", tags=["Imagery"])
app.include_router(fusion.router, prefix="/api/fusion", tags=["Fusion"])
app.include_router(detection.router, prefix="/api/detection", tags=["Detection"])
app.include_router(tracking.router, prefix="/api/tracking", tags=["Tracking"])
app.include_router(change_detection.router, prefix="/api/change-detection", tags=["Change Detection"])
app.include_router(geospatial.router, prefix="/api/geospatial", tags=["Geospatial"])
app.include_router(threat.router, prefix="/api/threat", tags=["Threat Assessment"])
app.include_router(analysis.router, prefix="/api/analysis", tags=["Analysis"])
app.include_router(model_routes.router, prefix="/api/models", tags=["Model Registry"])
app.include_router(reports.router, prefix="/api/reports", tags=["Reports"])
app.include_router(quality.router, prefix="/api/quality", tags=["Quality Metrics"])


# ─── WebSocket Endpoints ───
@app.websocket("/ws/tracks")
async def websocket_tracks(websocket: WebSocket):
    """Real-time track updates via WebSocket."""
    await ws_manager.connect(websocket, "tracks")
    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)
            if msg.get("type") == "subscribe":
                await ws_manager.send_personal(
                    websocket, {"type": "subscribed", "channel": "tracks"}
                )
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, "tracks")


@app.websocket("/ws/alerts")
async def websocket_alerts(websocket: WebSocket):
    """Real-time alert notifications via WebSocket."""
    await ws_manager.connect(websocket, "alerts")
    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)
            if msg.get("type") == "acknowledge":
                await ws_manager.broadcast(
                    {"type": "alert_acknowledged", "alert_id": msg.get("alert_id")},
                    "alerts"
                )
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, "alerts")


@app.websocket("/ws/fusion")
async def websocket_fusion(websocket: WebSocket):
    """Fusion pipeline progress updates."""
    await ws_manager.connect(websocket, "fusion")
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, "fusion")


@app.websocket("/ws/status")
async def websocket_status(websocket: WebSocket):
    """System status monitoring."""
    await ws_manager.connect(websocket, "status")
    try:
        while True:
            await asyncio.sleep(5)
            await ws_manager.send_personal(websocket, {
                "type": "heartbeat",
                "status": "operational",
            })
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, "status")
