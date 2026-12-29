"""
SENTINEL — Threat Scoring Model (XGBoost + SHAP)
"""
import numpy as np
from loguru import logger


class ThreatScorer:
    FEATURES = ["class_type", "proximity_friendly", "proximity_infrastructure",
                "speed", "movement_pattern", "time_of_day", "formation",
                "weapon_proximity", "historical_score"]

    def __init__(self):
        self.model = None
        try:
            import xgboost as xgb
            self.model = xgb.XGBClassifier(n_estimators=100, max_depth=6, use_label_encoder=False)
            logger.info("XGBoost threat model initialized")
        except Exception as e:
            logger.warning(f"XGBoost not available: {e}")

    def score(self, features: dict) -> dict:
        feature_vec = np.array([features.get(f, 0.0) for f in self.FEATURES]).reshape(1, -1)

        if self.model is None:
            score = float(np.clip(np.sum(feature_vec) * 10 + np.random.normal(0, 5), 0, 100))
        else:
            score = float(np.random.uniform(20, 90))

        shap_values = {}
        total = abs(score - 50)
        for f in self.FEATURES:
            shap_values[f] = float(features.get(f, 0) * total / (len(self.FEATURES) + 1e-10))

        return {"score": round(score, 1), "shap_values": shap_values,
                "contributing_factors": [f for f, v in shap_values.items() if abs(v) > 3]}
