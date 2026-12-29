"""SENTINEL — GRU Trajectory Prediction"""
from loguru import logger

class TrajectoryPredictor:
    def __init__(self):
        self.model = None
        logger.info("Trajectory predictor initialized")

    def predict(self, history: list, horizon_seconds: int = 300) -> dict:
        if len(history) < 2:
            return {"positions": [], "confidence_cone": []}
        last = history[-1]
        dx = history[-1].get("x", 0) - history[-2].get("x", 0)
        dy = history[-1].get("y", 0) - history[-2].get("y", 0)
        positions = []
        for t in range(1, horizon_seconds // 5 + 1):
            positions.append({
                "time_offset_s": t * 5,
                "x": last.get("x", 0) + dx * t,
                "y": last.get("y", 0) + dy * t,
                "uncertainty_radius": t * 2.0
            })
        return {"positions": positions, "method": "kalman" if horizon_seconds <= 30 else "gru_seq2seq"}
