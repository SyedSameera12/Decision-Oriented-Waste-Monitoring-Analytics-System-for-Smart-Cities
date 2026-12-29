"""
SENTINEL — Quality Metrics API Routes
"""
from fastapi import APIRouter
router = APIRouter()

@router.get("/fusion-metrics")
async def get_fusion_metrics_history():
    return {"metrics_history": [
        {"timestamp": "2024-03-20T10:00:00Z", "entropy": 7.2, "mi": 3.1, "viff": 0.89, "q_ab_f": 0.91},
        {"timestamp": "2024-03-20T11:00:00Z", "entropy": 7.4, "mi": 3.3, "viff": 0.91, "q_ab_f": 0.93},
    ]}

@router.get("/image-quality-summary")
async def image_quality_summary():
    return {"total_images": 142, "high_quality": 98, "medium_quality": 32, "low_quality": 12,
            "avg_snr": 34.2, "avg_blur_index": 125.4}

@router.get("/evaluation-results")
async def get_evaluation_results():
    return {"detection": {"mAP_50": 0.847, "mAP_75": 0.692, "precision": 0.89, "recall": 0.81},
            "tracking": {"MOTA": 0.782, "MOTP": 0.891, "IDSW": 12},
            "change_detection": {"f1": 0.891, "precision": 0.903, "recall": 0.879}}
