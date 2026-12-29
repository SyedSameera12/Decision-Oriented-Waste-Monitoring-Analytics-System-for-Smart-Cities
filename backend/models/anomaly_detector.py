"""
SENTINEL — Anomaly Detection (Isolation Forest)
"""
import numpy as np
from loguru import logger

class AnomalyDetector:
    def __init__(self):
        self.model = None
        try:
            from sklearn.ensemble import IsolationForest
            self.model = IsolationForest(contamination=0.05, random_state=42, n_estimators=200)
            logger.info("Isolation Forest initialized")
        except Exception as e:
            logger.warning(f"sklearn not available: {e}")

    def fit(self, data: np.ndarray):
        if self.model:
            self.model.fit(data)

    def detect(self, features: np.ndarray) -> list:
        if self.model is None:
            return [{"anomaly_score": 0.5, "is_anomaly": False}]
        scores = self.model.decision_function(features)
        predictions = self.model.predict(features)
        return [{"anomaly_score": float(-s), "is_anomaly": bool(p == -1)}
                for s, p in zip(scores, predictions)]
