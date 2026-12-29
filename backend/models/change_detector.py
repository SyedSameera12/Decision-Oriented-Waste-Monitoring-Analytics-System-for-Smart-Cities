"""SENTINEL — Siamese Change Detection Network"""
import numpy as np
import cv2
from loguru import logger

class ChangeDetector:
    def __init__(self, threshold: float = 0.6):
        self.threshold = threshold

    def detect_changes(self, pre_image: np.ndarray, post_image: np.ndarray) -> dict:
        pre_gray = cv2.cvtColor(pre_image, cv2.COLOR_BGR2GRAY) if len(pre_image.shape) == 3 else pre_image
        post_gray = cv2.cvtColor(post_image, cv2.COLOR_BGR2GRAY) if len(post_image.shape) == 3 else post_image
        h = min(pre_gray.shape[0], post_gray.shape[0])
        w = min(pre_gray.shape[1], post_gray.shape[1])
        diff = cv2.absdiff(pre_gray[:h, :w], post_gray[:h, :w]).astype(np.float64)
        diff_norm = diff / 255.0
        change_mask = (diff_norm > self.threshold).astype(np.uint8)
        contours, _ = cv2.findContours(change_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        events = []
        for c in contours:
            if cv2.contourArea(c) > 50:
                x, y, cw, ch = cv2.boundingRect(c)
                M = cv2.moments(c)
                cx = int(M["m10"] / (M["m00"] + 1e-10))
                cy = int(M["m01"] / (M["m00"] + 1e-10))
                events.append({"bbox": {"x": x, "y": y, "w": cw, "h": ch},
                              "centroid": {"x": cx, "y": cy},
                              "magnitude": float(np.mean(diff_norm[y:y+ch, x:x+cw])),
                              "area": float(cv2.contourArea(c))})
        logger.info(f"Change detection: {len(events)} events found")
        return {"change_mask": change_mask, "events": events, "total_change_pct": float(np.mean(change_mask) * 100)}
