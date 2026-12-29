"""
SENTINEL — Conformal Prediction for calibrated confidence intervals.
"""
import numpy as np
from loguru import logger


class ConformalPredictor:
    """Conformal prediction for guaranteed coverage confidence intervals."""

    def __init__(self, alpha: float = 0.05):
        self.alpha = alpha  # 1 - alpha = coverage guarantee (default 95%)
        self.calibration_scores = []

    def calibrate(self, true_labels: np.ndarray, prediction_probs: np.ndarray):
        """Calibrate using holdout set of verified labels."""
        n = len(true_labels)
        scores = []
        for i in range(n):
            true_class = int(true_labels[i])
            score = 1.0 - prediction_probs[i, true_class]
            scores.append(score)
        self.calibration_scores = sorted(scores)
        logger.info(f"Conformal calibration: {n} samples, alpha={self.alpha}")

    def predict_set(self, probs: np.ndarray) -> dict:
        """Predict a set of classes guaranteed to contain the true class."""
        if not self.calibration_scores:
            # Uncalibrated fallback
            sorted_idx = np.argsort(-probs)
            return {"prediction_set": sorted_idx[:2].tolist(), "set_size": 2,
                    "coverage_guarantee": 1 - self.alpha, "calibrated": False}

        n = len(self.calibration_scores)
        q_level = np.ceil((n + 1) * (1 - self.alpha)) / n
        q_idx = min(int(q_level * n), n - 1)
        threshold = self.calibration_scores[q_idx]

        prediction_set = []
        for cls_idx in range(len(probs)):
            if 1.0 - probs[cls_idx] <= threshold:
                prediction_set.append(cls_idx)

        if not prediction_set:
            prediction_set = [int(np.argmax(probs))]

        return {
            "prediction_set": prediction_set,
            "set_size": len(prediction_set),
            "coverage_guarantee": 1 - self.alpha,
            "threshold": float(threshold),
            "calibrated": True,
        }
