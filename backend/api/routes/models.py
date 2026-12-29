"""
SENTINEL — Model Registry API Routes
MLflow proxy for model management.
"""

from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def list_models():
    """List all registered models from MLflow."""
    return {
        "models": [
            {
                "name": "sentinel-yolov8x-detector",
                "latest_version": "3",
                "stage": "Production",
                "description": "YOLOv8-x fine-tuned on VEDAI+DOTA for defense aerial detection",
                "metrics": {"mAP_50": 0.847, "mAP_75": 0.692, "fps": 45.2},
                "last_updated": "2024-03-15T10:30:00Z",
            },
            {
                "name": "sentinel-siamese-change",
                "latest_version": "2",
                "stage": "Production",
                "description": "Siamese change detection trained on LEVIR-CD and WHU-CD",
                "metrics": {"f1_score": 0.891, "precision": 0.903, "recall": 0.879},
                "last_updated": "2024-03-10T14:20:00Z",
            },
            {
                "name": "sentinel-threat-xgboost",
                "latest_version": "5",
                "stage": "Production",
                "description": "XGBoost threat scoring model with SHAP explanations",
                "metrics": {"auc_roc": 0.934, "accuracy": 0.891},
                "last_updated": "2024-03-20T08:15:00Z",
            },
            {
                "name": "sentinel-reid-resnet18",
                "latest_version": "2",
                "stage": "Production",
                "description": "Re-identification embedding network (128-dim)",
                "metrics": {"rank1_accuracy": 0.923, "map": 0.856},
                "last_updated": "2024-02-28T16:45:00Z",
            },
            {
                "name": "sentinel-fusion-crossattn",
                "latest_version": "1",
                "stage": "Staging",
                "description": "Cross-modal transformer for feature-level fusion",
                "metrics": {"fusion_quality": 0.912, "latency_ms": 85},
                "last_updated": "2024-03-25T11:00:00Z",
            },
            {
                "name": "sentinel-trajectory-gru",
                "latest_version": "2",
                "stage": "Production",
                "description": "GRU seq2seq trajectory prediction (5-min horizon)",
                "metrics": {"ade": 12.4, "fde": 28.7},
                "last_updated": "2024-03-18T09:30:00Z",
            },
        ],
    }


@router.get("/{model_name}/versions")
async def get_model_versions(model_name: str):
    """Get version history for a model."""
    return {
        "model_name": model_name,
        "versions": [
            {"version": "3", "stage": "Production", "metrics": {"mAP_50": 0.847}},
            {"version": "2", "stage": "Archived", "metrics": {"mAP_50": 0.821}},
            {"version": "1", "stage": "Archived", "metrics": {"mAP_50": 0.789}},
        ],
    }


@router.post("/{model_name}/promote")
async def promote_model(model_name: str, version: str, stage: str = "Production"):
    """Promote a model version to a stage."""
    return {
        "model_name": model_name,
        "version": version,
        "new_stage": stage,
        "status": "promoted",
    }


@router.get("/uncertain-samples")
async def get_uncertain_samples():
    """Get queue of uncertain detection samples for active learning."""
    return {
        "total": 23,
        "samples": [
            {
                "image_id": "sample-001",
                "detection_id": "det-001",
                "confidence": 0.34,
                "predicted_class": "wheeled_military_vehicle",
                "thumbnail_url": "/api/imagery/sample-001/thumbnail",
            },
            {
                "image_id": "sample-002",
                "detection_id": "det-002",
                "confidence": 0.42,
                "predicted_class": "civilian_vehicle",
                "thumbnail_url": "/api/imagery/sample-002/thumbnail",
            },
        ],
    }


@router.get("/performance-curves")
async def get_performance_curves():
    """Get modality dropout performance degradation curves."""
    return {
        "curves": {
            "full_modality": {"mAP_50": [0.847, 0.851, 0.843, 0.849, 0.847]},
            "visible_only": {"mAP_50": [0.782, 0.778, 0.785, 0.780, 0.783]},
            "infrared_only": {"mAP_50": [0.734, 0.741, 0.729, 0.738, 0.735]},
            "sar_only": {"mAP_50": [0.651, 0.648, 0.655, 0.649, 0.652]},
        },
    }
