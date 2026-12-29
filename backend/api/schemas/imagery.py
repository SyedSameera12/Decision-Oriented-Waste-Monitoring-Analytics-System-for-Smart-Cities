"""
SENTINEL — Pydantic Schemas for Imagery
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID


class ImageryUploadResponse(BaseModel):
    id: UUID
    filename: str
    storage_path: str
    modality: str
    width: Optional[int] = None
    height: Optional[int] = None
    bands: Optional[int] = None
    quality_metrics: Dict[str, Any] = {}
    created_at: datetime


class ImageryMetadata(BaseModel):
    id: UUID
    sensor_id: Optional[UUID] = None
    filename: str
    modality: str
    acquisition_time: Optional[datetime] = None
    gsd: Optional[float] = None
    width: Optional[int] = None
    height: Optional[int] = None
    bands: Optional[int] = 1
    bit_depth: Optional[int] = 8
    radiometric_calibrated: bool = False
    georeferenced: bool = False
    quality_metrics: Dict[str, Any] = {}
    created_at: datetime


class ImageryList(BaseModel):
    total: int
    items: List[ImageryMetadata]


class QualityAssessment(BaseModel):
    snr: float = Field(description="Signal-to-noise ratio (dB)")
    blur_index: float = Field(description="Laplacian variance blur index")
    entropy: float = Field(description="Shannon entropy")
    mtf: Optional[float] = Field(None, description="Modulation Transfer Function")
    blocking_artifact: Optional[float] = None
    overall_quality: str = Field(description="low / medium / high")
