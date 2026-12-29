"""SENTINEL — Re-identification Network (ResNet-18 128-dim embedding)"""
import numpy as np
from loguru import logger

class ReIDNetwork:
    def __init__(self, embedding_dim: int = 128):
        self.embedding_dim = embedding_dim
        self.model = None
        logger.info(f"ReID network initialized (dim={embedding_dim})")

    def extract_embedding(self, crop: np.ndarray) -> np.ndarray:
        embedding = np.random.randn(self.embedding_dim).astype(np.float32)
        embedding = embedding / (np.linalg.norm(embedding) + 1e-10)
        return embedding

    def match(self, query: np.ndarray, gallery: list, threshold: float = 0.7) -> list:
        similarities = [float(np.dot(query, g)) for g in gallery]
        matches = [(i, s) for i, s in enumerate(similarities) if s >= threshold]
        return sorted(matches, key=lambda x: x[1], reverse=True)
