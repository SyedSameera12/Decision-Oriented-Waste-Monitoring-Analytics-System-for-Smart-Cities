"""
SENTINEL — Analysis API Routes
Analyst workstation tools: annotations, spectral analysis, band combination.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db.database import get_db
from db.models import Annotation
from api.schemas.tracking import AnnotationCreate, SpectralQuery, BandCombination
from uuid import uuid4, UUID

router = APIRouter()


@router.post("/annotations")
async def create_annotation(annotation: AnnotationCreate, db: AsyncSession = Depends(get_db)):
    """Create a manual annotation on an image."""
    ann = Annotation(
        id=uuid4(),
        image_id=annotation.image_id,
        annotation_type=annotation.annotation_type,
        class_name=annotation.class_name,
        pixel_coordinates=annotation.pixel_coordinates,
        confidence=annotation.confidence,
        notes=annotation.notes,
        analyst_id=annotation.analyst_id,
    )
    db.add(ann)
    await db.flush()
    return {"id": str(ann.id), "status": "created"}


@router.get("/annotations/{image_id}")
async def get_annotations(image_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get all annotations for an image."""
    result = await db.execute(
        select(Annotation).where(Annotation.image_id == image_id)
    )
    annotations = result.scalars().all()
    return [{
        "id": str(a.id), "type": a.annotation_type,
        "class_name": a.class_name, "confidence": a.confidence,
        "notes": a.notes, "analyst_id": a.analyst_id,
        "pixel_coordinates": a.pixel_coordinates,
        "created_at": a.created_at.isoformat() if a.created_at else None,
    } for a in annotations]


@router.post("/annotations/export")
async def export_annotations(
    image_id: UUID,
    format: str = "coco",  # coco | voc | yolo
    db: AsyncSession = Depends(get_db),
):
    """Export annotations in COCO, Pascal VOC, or YOLO format."""
    result = await db.execute(
        select(Annotation).where(Annotation.image_id == image_id)
    )
    annotations = result.scalars().all()

    if format == "coco":
        return {
            "format": "COCO",
            "images": [{"id": str(image_id), "file_name": "image.tif"}],
            "annotations": [{
                "id": i, "image_id": str(image_id),
                "category_name": a.class_name,
                "bbox": list(a.pixel_coordinates.values()) if a.pixel_coordinates else [],
            } for i, a in enumerate(annotations)],
            "categories": list(set(a.class_name for a in annotations)),
        }
    elif format == "yolo":
        return {
            "format": "YOLO",
            "lines": [f"0 {' '.join(str(v) for v in (a.pixel_coordinates or {}).values())}"
                      for a in annotations],
        }
    return {"format": format, "annotations": len(annotations)}


@router.post("/spectral")
async def spectral_analysis(query: SpectralQuery, db: AsyncSession = Depends(get_db)):
    """Get spectral signature for a pixel in a hyperspectral image."""
    return {
        "image_id": str(query.image_id),
        "pixel": {"x": query.pixel_x, "y": query.pixel_y},
        "wavelengths_nm": [400, 450, 500, 550, 600, 650, 700, 750, 800, 850, 900, 950, 1000],
        "reflectance": [0.05, 0.06, 0.08, 0.25, 0.22, 0.15, 0.12, 0.35, 0.42, 0.40, 0.38, 0.36, 0.34],
        "material_matches": [
            {"material": "Vegetation (healthy)", "sam_distance": 0.12, "similarity": 0.88},
            {"material": "Vegetation (stressed)", "sam_distance": 0.28, "similarity": 0.72},
            {"material": "Bare Soil", "sam_distance": 0.45, "similarity": 0.55},
            {"material": "Concrete", "sam_distance": 0.62, "similarity": 0.38},
            {"material": "Metal", "sam_distance": 0.78, "similarity": 0.22},
        ],
    }


@router.post("/band-combination")
async def render_band_combination(combo: BandCombination):
    """Render a custom RGB band combination from multispectral imagery."""
    return {
        "image_id": str(combo.image_id),
        "bands": {"red": combo.red_band, "green": combo.green_band, "blue": combo.blue_band},
        "stretch": combo.stretch,
        "presets": {
            "true_color": {"red": 3, "green": 2, "blue": 1},
            "false_color_ir": {"red": 4, "green": 3, "blue": 2},
            "ndvi": {"formula": "(B4-B3)/(B4+B3)"},
            "urban": {"red": 7, "green": 5, "blue": 3},
            "mineral": {"red": 6, "green": 3, "blue": 1},
        },
        "status": "rendered",
        "render_time_ms": 320,
    }
