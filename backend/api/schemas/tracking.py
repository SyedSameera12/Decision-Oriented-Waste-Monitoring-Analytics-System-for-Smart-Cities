"""
SENTINEL — Pydantic Schemas for Threat, Change Detection, Geospatial, Analysis
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID


# ─── Threat Assessment ───
class ThreatScore(BaseModel):
    entity_id: UUID
    score: float = Field(ge=0, le=100)
    class_name: str
    shap_values: Dict[str, float] = {}
    contributing_factors: List[str] = []
    timestamp: datetime


class COARecommendation(BaseModel):
    template_name: str
    confidence: float
    response_action: str
    critical_vulnerability: Optional[Dict[str, Any]] = None
    projected_situation: Optional[Dict[str, Any]] = None


class ThreatAssessment(BaseModel):
    total_entities: int
    high_threats: int
    threat_scores: List[ThreatScore]
    coa_recommendations: List[COARecommendation] = []
    anomalies: List[Dict[str, Any]] = []


# ─── Change Detection ───
class ChangeDetectionRequest(BaseModel):
    pre_image_id: UUID
    post_image_id: UUID
    threshold: float = 0.6
    method: str = "siamese"  # siamese | sar_coherence


class ChangeEventResponse(BaseModel):
    id: UUID
    change_type: str
    change_magnitude: float
    centroid: Dict[str, float]
    severity: str
    detected_at: datetime


# ─── Geospatial ───
class ViewshedRequest(BaseModel):
    latitude: float
    longitude: float
    observer_height: float = 2.0
    max_range: float = 10000.0  # meters
    dem_source: str = "srtm30"


class ViewshedResponse(BaseModel):
    task_id: str
    status: str
    message: str


class SpatialQueryRequest(BaseModel):
    latitude: float
    longitude: float
    radius_km: float = 5.0
    class_filter: Optional[List[str]] = None
    time_range_hours: float = 6.0


# ─── Analysis ───
class AnnotationCreate(BaseModel):
    image_id: UUID
    annotation_type: str = "bbox"
    class_name: str
    pixel_coordinates: Dict[str, Any]
    confidence: str = "medium"
    notes: Optional[str] = None
    analyst_id: Optional[str] = None


class SpectralQuery(BaseModel):
    image_id: UUID
    pixel_x: int
    pixel_y: int


class BandCombination(BaseModel):
    image_id: UUID
    red_band: int
    green_band: int
    blue_band: int
    stretch: str = "linear"  # linear | histogram | minmax


# ─── Reports ───
class ReportRequest(BaseModel):
    title: str
    session_start: datetime
    session_end: datetime
    include_detections: bool = True
    include_threats: bool = True
    include_changes: bool = True
    include_annotations: bool = True
    classification: str = "UNCLASSIFIED"
    generated_by: Optional[str] = None
