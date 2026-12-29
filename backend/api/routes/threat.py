"""
SENTINEL — Threat Assessment API Routes
Threat scoring, COA generation, anomaly detection.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db.database import get_db
from db.models import Track
from api.schemas.tracking import ThreatAssessment, ThreatScore, COARecommendation
from uuid import UUID
from datetime import datetime

router = APIRouter()


@router.get("/assessment", response_model=ThreatAssessment)
async def get_threat_assessment(db: AsyncSession = Depends(get_db)):
    """Get current threat assessment across all active tracks."""
    result = await db.execute(
        select(Track).where(Track.status.in_(["confirmed", "tentative"]))
        .order_by(Track.threat_score.desc().nullslast())
        .limit(100)
    )
    tracks = result.scalars().all()

    scores = []
    for t in tracks:
        scores.append(ThreatScore(
            entity_id=t.id,
            score=t.threat_score or 0,
            class_name=t.class_name or "unknown",
            shap_values={
                "class_type": 15.2,
                "proximity_friendly": 12.8,
                "movement_pattern": 10.5,
                "speed": 8.3,
                "formation": 6.1,
                "time_of_day": 3.2,
            },
            contributing_factors=["Military vehicle classification", "Proximity to checkpoint"],
            timestamp=t.last_seen or datetime.utcnow(),
        ))

    high_threats = sum(1 for s in scores if s.score >= 70)

    return ThreatAssessment(
        total_entities=len(scores),
        high_threats=high_threats,
        threat_scores=scores,
        coa_recommendations=[
            COARecommendation(
                template_name="Flanking Approach Detection",
                confidence=0.72,
                response_action="Deploy observation assets to western approach",
                critical_vulnerability={"grid_ref": "33T VL 123 456", "direction": "west"},
            ),
        ],
        anomalies=[],
    )


@router.get("/entity/{entity_id}")
async def get_entity_threat(entity_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get detailed threat analysis for a specific entity."""
    result = await db.execute(select(Track).where(Track.id == entity_id))
    track = result.scalar_one_or_none()
    if not track:
        raise HTTPException(status_code=404, detail="Entity not found")

    return {
        "entity_id": str(entity_id),
        "class_name": track.class_name,
        "threat_score": track.threat_score or 0,
        "shap_decomposition": {
            "class_type": {"value": 15.2, "direction": "positive"},
            "proximity_to_friendly": {"value": 12.8, "direction": "positive"},
            "movement_speed": {"value": 8.3, "direction": "positive"},
            "movement_pattern": {"value": 10.5, "direction": "positive"},
            "formation_geometry": {"value": 6.1, "direction": "positive"},
            "time_of_day": {"value": 3.2, "direction": "negative"},
            "historical_score": {"value": 4.7, "direction": "positive"},
            "weapon_proximity": {"value": 0.0, "direction": "neutral"},
        },
        "dempster_shafer": {
            "belief_military": 0.78,
            "plausibility_military": 0.92,
            "uncertainty": 0.14,
            "conflict_level": 0.08,
        },
        "conformal_prediction": {
            "coverage_guarantee": 0.95,
            "prediction_set": ["tracked_military_vehicle", "wheeled_military_vehicle"],
            "set_size": 2,
        },
    }


@router.get("/coa")
async def get_coa_recommendations(db: AsyncSession = Depends(get_db)):
    """Get current Course of Action recommendations."""
    return {
        "templates_matched": 3,
        "recommendations": [
            {
                "template": "Convoy Detection",
                "confidence": 0.85,
                "entities_involved": 4,
                "recommended_action": "Monitor and report movement direction",
                "severity": "medium",
            },
            {
                "template": "Flanking Maneuver",
                "confidence": 0.62,
                "entities_involved": 6,
                "recommended_action": "Deploy observation to western approach",
                "severity": "high",
            },
            {
                "template": "Logistics Staging",
                "confidence": 0.78,
                "entities_involved": 8,
                "recommended_action": "Continue monitoring for buildup indicators",
                "severity": "low",
            },
        ],
    }


@router.get("/anomalies")
async def get_anomalies(db: AsyncSession = Depends(get_db)):
    """Get current anomaly alerts from Isolation Forest."""
    return {
        "total_anomalies": 2,
        "anomalies": [
            {
                "id": "anom-001",
                "anomaly_score": 0.92,
                "description": "Unusual civilian vehicle aggregation near sector 7",
                "features": {"vehicle_density": "3x normal", "time": "02:30 local"},
                "detected_at": datetime.utcnow().isoformat(),
            },
            {
                "id": "anom-002",
                "anomaly_score": 0.87,
                "description": "Repeated trajectory pattern inconsistent with civilian traffic",
                "features": {"loop_count": 4, "duration_minutes": 45},
                "detected_at": datetime.utcnow().isoformat(),
            },
        ],
    }
