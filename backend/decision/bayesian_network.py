"""
SENTINEL — Dynamic Bayesian Network for temporal decision fusion.
"""
import numpy as np


class BayesianTracker:
    """Dynamic Bayesian Network for temporal target classification fusion."""

    def __init__(self, classes: list, transition_decay: float = 0.95):
        self.classes = classes
        self.n = len(classes)
        self.transition_decay = transition_decay
        # Transition matrix: high self-transition probability
        self.transition = np.eye(self.n) * transition_decay
        remaining = (1.0 - transition_decay) / (self.n - 1) if self.n > 1 else 0
        self.transition += remaining * (1 - np.eye(self.n))

    def update(self, prior: np.ndarray, observation: np.ndarray) -> np.ndarray:
        """Bayesian update: prior * likelihood, normalized."""
        predicted = self.transition.T @ prior
        posterior = predicted * observation
        total = np.sum(posterior)
        if total > 0:
            posterior /= total
        else:
            posterior = np.ones(self.n) / self.n
        return posterior

    def predict_forward(self, current: np.ndarray, steps: int = 1) -> np.ndarray:
        """Predict belief state forward in time (increasing uncertainty)."""
        state = current.copy()
        for _ in range(steps):
            state = self.transition.T @ state
        return state

    def get_classification(self, belief: np.ndarray) -> dict:
        """Get best classification with confidence."""
        best_idx = int(np.argmax(belief))
        return {
            "class": self.classes[best_idx],
            "confidence": float(belief[best_idx]),
            "belief_distribution": {c: float(b) for c, b in zip(self.classes, belief)},
        }
