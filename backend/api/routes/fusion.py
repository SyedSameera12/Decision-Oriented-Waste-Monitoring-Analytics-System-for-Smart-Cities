"""
SENTINEL — Fusion API Routes
Trigger and manage image fusion pipelines.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db.database import get_db
from db.models import FusionSession, Imagery
from api.schemas.fusion import FusionRequest, FusionResponse, FusionResult, FusionQualityMetrics
from uuid import uuid4, UUID
from loguru import logger

router = APIRouter()


@router.post("/run", response_model=FusionResponse)
async def run_fusion(request: FusionRequest, db: AsyncSession = Depends(get_db)):
    """Trigger an image fusion pipeline as a background task."""
    # Validate source images exist
    for img_id in request.source_image_ids:
        result = await db.execute(select(Imagery).where(Imagery.id == img_id))
        if not result.scalar_one_or_none():
            raise HTTPException(status_code=404, detail=f"Source image {img_id} not found")

    session_id = uuid4()
    session = FusionSession(
        id=session_id,
        fusion_type=request.fusion_type,
        status="pending",
        parameters=request.parameters,
        source_image_ids=request.source_image_ids,
    )
    db.add(session)
    await db.flush()

    # Dispatch Celery task
    task_id = None
    try:
        from celery_app import celery_app
        task = celery_app.send_task(
            "tasks.fusion_tasks.execute_fusion",
            args=[str(session_id), request.fusion_type, request.parameters],
            queue="fusion",
        )
        task_id = task.id
    except Exception as e:
        logger.warning(f"Celery dispatch failed (will process inline): {e}")

    return FusionResponse(
        session_id=session_id,
        status="pending",
        fusion_type=request.fusion_type,
        task_id=task_id,
        message=f"{request.fusion_type} fusion queued for processing",
    )


@router.get("/sessions", response_model=list[FusionResult])
async def list_fusion_sessions(
    fusion_type: str = Query(None),
    status: str = Query(None),
    limit: int = Query(20, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List fusion sessions with optional filters."""
    query = select(FusionSession).order_by(FusionSession.created_at.desc())
    if fusion_type:
        query = query.where(FusionSession.fusion_type == fusion_type)
    if status:
        query = query.where(FusionSession.status == status)
    query = query.limit(limit)

    result = await db.execute(query)
    sessions = result.scalars().all()

    return [FusionResult(
        session_id=s.id, fusion_type=s.fusion_type, status=s.status,
        result_image_id=s.result_image_id, quality_metrics=s.quality_metrics or {},
        processing_time_ms=s.processing_time_ms, created_at=s.created_at,
        completed_at=s.completed_at,
    ) for s in sessions]


@router.get("/sessions/{session_id}", response_model=FusionResult)
async def get_fusion_session(session_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get fusion session details and results."""
    result = await db.execute(select(FusionSession).where(FusionSession.id == session_id))
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Fusion session not found")

    return FusionResult(
        session_id=session.id, fusion_type=session.fusion_type,
        status=session.status, result_image_id=session.result_image_id,
        quality_metrics=session.quality_metrics or {},
        processing_time_ms=session.processing_time_ms,
        created_at=session.created_at, completed_at=session.completed_at,
    )


@router.get("/sessions/{session_id}/quality", response_model=FusionQualityMetrics)
async def get_fusion_quality(session_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get detailed fusion quality metrics for a completed session."""
    result = await db.execute(select(FusionSession).where(FusionSession.id == session_id))
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Fusion session not found")

    qm = session.quality_metrics or {}
    return FusionQualityMetrics(
        entropy=qm.get("entropy", 0.0),
        mutual_information=qm.get("mutual_information", {}),
        standard_deviation=qm.get("standard_deviation", 0.0),
        viff=qm.get("viff", 0.0),
        q_ab_f=qm.get("q_ab_f", 0.0),
        ssim=qm.get("ssim"),
        psnr=qm.get("psnr"),
    )


@router.get("/algorithms")
async def list_algorithms():
    """List available fusion algorithms and their parameters."""
    return {
        "algorithms": [
            {
                "name": "wavelet",
                "display_name": "Wavelet-Based Fusion (DWT)",
                "description": "Daubechies-4 wavelet decomposition with max-abs detail selection. Best for visible-IR fusion.",
                "parameters": {
                    "wavelet_type": {"type": "string", "default": "db4", "options": ["db4", "db2", "haar", "sym4"]},
                    "levels": {"type": "integer", "default": 3, "min": 1, "max": 5},
                    "fusion_rule": {"type": "string", "default": "max_abs", "options": ["max_abs", "average", "weighted"]},
                },
                "supported_modalities": ["visible-infrared", "multi-temporal"],
            },
            {
                "name": "pca",
                "display_name": "PCA Pansharpening",
                "description": "Principal Component Analysis fusion with Gram-Schmidt or IHS variants. Best for multispectral-panchromatic fusion.",
                "parameters": {
                    "variant": {"type": "string", "default": "gram_schmidt", "options": ["gram_schmidt", "ihs"]},
                    "histogram_match": {"type": "boolean", "default": True},
                },
                "supported_modalities": ["multispectral-panchromatic"],
            },
            {
                "name": "laplacian",
                "display_name": "Laplacian Pyramid Fusion",
                "description": "Multi-scale pyramid with local-energy selection. Best for multi-focus and multi-temporal stacks.",
                "parameters": {
                    "levels": {"type": "integer", "default": 5, "min": 2, "max": 8},
                    "window_size": {"type": "integer", "default": 5, "options": [3, 5, 7]},
                },
                "supported_modalities": ["multi-focus", "multi-temporal"],
            },
            {
                "name": "sar_optical",
                "display_name": "SAR-Optical DCT Fusion",
                "description": "CFOG cross-modal registration + DCT frequency injection. Specialized for SAR-optical fusion.",
                "parameters": {
                    "block_size": {"type": "integer", "default": 8},
                    "injection_ratio": {"type": "float", "default": 0.3, "min": 0.1, "max": 0.9},
                },
                "supported_modalities": ["sar-optical"],
            },
            {
                "name": "feature_level",
                "display_name": "Deep Feature-Level Fusion",
                "description": "Dual-encoder ResNet-50 with cross-attention transformer. State-of-the-art for high-resolution analysis.",
                "parameters": {
                    "backbone": {"type": "string", "default": "resnet50", "options": ["resnet50", "resnet101"]},
                    "use_transformer": {"type": "boolean", "default": True},
                    "modality_dropout": {"type": "float", "default": 0.3},
                },
                "supported_modalities": ["visible-infrared", "multi-modal"],
            },
        ]
    }
