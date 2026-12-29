"""
SENTINEL — ByteTrack + SORT Hybrid Tracker
Multi-object tracking with Kalman filter and lifecycle management.
"""
import numpy as np
import uuid


class KalmanTracker:
    """Single-object Kalman filter tracker."""
    def __init__(self, bbox, class_name, track_id=None):
        self.id = track_id or str(uuid.uuid4())
        self.class_name = class_name
        self.bbox = bbox  # [x, y, w, h]
        self.state = np.array([bbox[0], bbox[1], bbox[2], bbox[3], 0, 0], dtype=np.float64)
        self.age = 0
        self.hits = 1
        self.time_since_update = 0
        self.status = "tentative"
        self.history = []
        self.embedding = None

    def predict(self):
        self.state[0] += self.state[4]
        self.state[1] += self.state[5]
        self.age += 1
        self.time_since_update += 1
        return self.state[:4]

    def update(self, bbox, confidence=1.0):
        self.state[4] = bbox[0] - self.state[0]
        self.state[5] = bbox[1] - self.state[1]
        self.state[:4] = bbox
        self.hits += 1
        self.time_since_update = 0
        self.history.append(bbox.copy())
        if self.hits >= 3 and self.status == "tentative":
            self.status = "confirmed"


class ByteTracker:
    """ByteTrack + SORT hybrid tracker with full lifecycle management."""

    def __init__(self, max_age: int = 60, min_hits: int = 3, iou_threshold: float = 0.3):
        self.max_age = max_age
        self.min_hits = min_hits
        self.iou_threshold = iou_threshold
        self.trackers = {}
        self.lost_trackers = {}
        self.frame_count = 0

    def update(self, detections: list) -> list:
        self.frame_count += 1

        # Predict existing trackers
        for tid, tracker in self.trackers.items():
            tracker.predict()

        if not detections:
            self._age_trackers()
            return self._get_active_tracks()

        # Split detections into high/low confidence (ByteTrack strategy)
        high_dets = [d for d in detections if d["confidence"] >= 0.5]
        low_dets = [d for d in detections if d["confidence"] < 0.5]

        # First association: high-confidence with existing tracks
        matched, unmatched_tracks, unmatched_dets = self._associate(
            list(self.trackers.values()), high_dets
        )

        for track, det in matched:
            bbox = [det["bbox"]["x"], det["bbox"]["y"], det["bbox"]["w"], det["bbox"]["h"]]
            track.update(np.array(bbox), det["confidence"])

        # Second association: remaining tracks with low-confidence detections
        remaining_tracks = [self.trackers[tid] for tid in unmatched_tracks]
        matched2, still_unmatched, _ = self._associate(remaining_tracks, low_dets)

        for track, det in matched2:
            bbox = [det["bbox"]["x"], det["bbox"]["y"], det["bbox"]["w"], det["bbox"]["h"]]
            track.update(np.array(bbox), det["confidence"])

        # Create new tracks from unmatched high-confidence detections
        for idx in unmatched_dets:
            det = high_dets[idx]
            bbox = [det["bbox"]["x"], det["bbox"]["y"], det["bbox"]["w"], det["bbox"]["h"]]
            tracker = KalmanTracker(np.array(bbox), det["class_name"])
            self.trackers[tracker.id] = tracker

        self._age_trackers()
        return self._get_active_tracks()

    def _associate(self, trackers, detections):
        if not trackers or not detections:
            return [], [t.id for t in trackers], list(range(len(detections)))

        iou_matrix = np.zeros((len(trackers), len(detections)))
        for i, t in enumerate(trackers):
            for j, d in enumerate(detections):
                bbox_d = [d["bbox"]["x"], d["bbox"]["y"], d["bbox"]["w"], d["bbox"]["h"]]
                iou_matrix[i, j] = self._iou(t.state[:4], bbox_d)

        matched = []
        unmatched_tracks = set(range(len(trackers)))
        unmatched_dets = set(range(len(detections)))

        for i in range(min(len(trackers), len(detections))):
            if iou_matrix.size == 0:
                break
            max_idx = np.unravel_index(np.argmax(iou_matrix), iou_matrix.shape)
            if iou_matrix[max_idx] >= self.iou_threshold:
                matched.append((trackers[max_idx[0]], detections[max_idx[1]]))
                unmatched_tracks.discard(max_idx[0])
                unmatched_dets.discard(max_idx[1])
                iou_matrix[max_idx[0], :] = 0
                iou_matrix[:, max_idx[1]] = 0

        return matched, [trackers[i].id for i in unmatched_tracks], list(unmatched_dets)

    def _iou(self, bbox1, bbox2):
        x1, y1 = max(bbox1[0], bbox2[0]), max(bbox1[1], bbox2[1])
        x2 = min(bbox1[0] + bbox1[2], bbox2[0] + bbox2[2])
        y2 = min(bbox1[1] + bbox1[3], bbox2[1] + bbox2[3])
        inter = max(0, x2 - x1) * max(0, y2 - y1)
        area1 = bbox1[2] * bbox1[3]
        area2 = bbox2[2] * bbox2[3]
        return inter / (area1 + area2 - inter + 1e-10)

    def _age_trackers(self):
        to_remove = []
        for tid, tracker in self.trackers.items():
            if tracker.time_since_update > self.max_age:
                tracker.status = "terminated"
                self.lost_trackers[tid] = tracker
                to_remove.append(tid)
            elif tracker.time_since_update > 5:
                tracker.status = "occluded"
        for tid in to_remove:
            del self.trackers[tid]

    def _get_active_tracks(self):
        return [{
            "id": t.id, "class_name": t.class_name, "status": t.status,
            "bbox": {"x": float(t.state[0]), "y": float(t.state[1]),
                     "w": float(t.state[2]), "h": float(t.state[3])},
            "velocity": {"vx": float(t.state[4]), "vy": float(t.state[5])},
            "hits": t.hits, "age": t.age,
        } for t in self.trackers.values()]
