"""
SENTINEL — Pydantic Schemas for Fusion
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID


class FusionRequest(BaseModel):
    source_image_ids: List[UUID] = Field(..., min_length=2, description="IDs of source images to fuse")
    fusion_type: str = Field("wavelet", description="wavelet | pca | laplacian | sar_optical | feature_level")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Algorithm-specific parameters")


class FusionResponse(BaseModel):
    session_id: UUID
    status: str
    fusion_type: str
    task_id: Optional[str] = None
    message: str


class FusionResult(BaseModel):
    session_id: UUID
    fusion_type: str
    status: str
    result_image_id: Optional[UUID] = None
    quality_metrics: Dict[str, float] = {}
    processing_time_ms: Optional[int] = None
    created_at: datetime
    completed_at: Optional[datetime] = None


class FusionQualityMetrics(BaseModel):
    entropy: float = Field(description="Information content measure")
    mutual_information: Dict[str, float] = Field(description="MI with each source")
    standard_deviation: float = Field(description="Contrast/detail measure")
    viff: float = Field(description="Visual Information Fidelity in Fusion")
    q_ab_f: float = Field(description="Edge information preservation index")
    ssim: Optional[float] = None
    psnr: Optional[float] = None
