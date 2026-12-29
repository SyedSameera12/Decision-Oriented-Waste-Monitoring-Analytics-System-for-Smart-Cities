"""
SENTINEL — Pydantic Schemas for Detection & Tracking
"""

from pydantic import BaseModel
from typing import Optional, Dict, Any, List, Tuple
from datetime import datetime
from uuid import UUID


class BoundingBox(BaseModel):
    x: float
    y: float
    w: float
    h: float


class DetectionResult(BaseModel):
    id: UUID
    class_name: str
    class_id: int
    confidence: float
    conformal_interval: Optional[Tuple[float, float]] = None
    bbox: BoundingBox
    geolocation: Optional[Dict[str, float]] = None
    threat_score: Optional[float] = None


class DetectionResponse(BaseModel):
    image_id: UUID
    model_version: str
    total_detections: int
    processing_time_ms: int
    detections: List[DetectionResult]


class DetectionRequest(BaseModel):
    image_id: UUID
    confidence_threshold: float = 0.25
    iou_threshold: float = 0.45
    classes: Optional[List[str]] = None


class TrackInfo(BaseModel):
    id: UUID
    track_label: Optional[str] = None
    status: str
    class_name: Optional[str] = None
    first_seen: datetime
    last_seen: datetime
    total_detections: int
    last_position: Optional[Dict[str, float]] = None
    last_velocity: Dict[str, float] = {"vx": 0, "vy": 0}
    threat_score: float = 0
    speed: Optional[float] = None


class TrackList(BaseModel):
    total: int
    active: int
    tracks: List[TrackInfo]


class TrackHistory(BaseModel):
    track_id: UUID
    states: List[Dict[str, Any]]
    trajectory: List[Dict[str, float]]
    predicted_positions: Optional[List[Dict[str, Any]]] = None
