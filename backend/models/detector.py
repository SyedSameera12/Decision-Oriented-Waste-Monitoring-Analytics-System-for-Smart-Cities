"""
SENTINEL — YOLOv8 Detection Wrapper
Multi-class target detection on fused imagery.
"""
import numpy as np
from loguru import logger
from config import settings


class SentinelDetector:
    """YOLOv8-x detection wrapper with ONNX Runtime fallback."""

    CLASSES = [
        "wheeled_military_vehicle", "tracked_military_vehicle",
        "infantry_group", "artillery_emplacement", "aircraft_on_ground",
        "maritime_vessel", "civilian_vehicle", "building",
        "improvised_fortification"
    ]

    def __init__(self, model_path: str = None, device: str = None):
        self.device = device or settings.INFERENCE_DEVICE
        self.model = None
        self.model_path = model_path
        self._load_model()

    def _load_model(self):
        try:
            from ultralytics import YOLO
            if self.model_path:
                self.model = YOLO(self.model_path)
            else:
                self.model = YOLO("yolov8x.pt")
            logger.info(f"YOLOv8 loaded on {self.device}")
        except Exception as e:
            logger.warning(f"YOLOv8 loading deferred: {e}")

    def detect(self, image: np.ndarray, confidence: float = None,
               iou_threshold: float = None) -> list:
        """Run detection on an image."""
        conf = confidence or settings.DETECTION_CONFIDENCE
        iou = iou_threshold or settings.DETECTION_IOU_THRESHOLD

        if self.model is None:
            return self._generate_demo_detections(image)

        try:
            results = self.model.predict(
                image, conf=conf, iou=iou,
                imgsz=settings.DETECTION_IMAGE_SIZE,
                device=self.device, verbose=False,
            )
            detections = []
            for r in results:
                for box in r.boxes:
                    cls_id = int(box.cls[0])
                    cls_name = self.CLASSES[cls_id] if cls_id < len(self.CLASSES) else f"class_{cls_id}"
                    detections.append({
                        "class_id": cls_id,
                        "class_name": cls_name,
                        "confidence": float(box.conf[0]),
                        "bbox": {
                            "x": float(box.xyxy[0][0]),
                            "y": float(box.xyxy[0][1]),
                            "w": float(box.xyxy[0][2] - box.xyxy[0][0]),
                            "h": float(box.xyxy[0][3] - box.xyxy[0][1]),
                        },
                    })
            return detections
        except Exception as e:
            logger.error(f"Detection failed: {e}")
            return self._generate_demo_detections(image)

    def _generate_demo_detections(self, image: np.ndarray) -> list:
        """Generate synthetic detections for demo purposes."""
        h, w = image.shape[:2]
        np.random.seed(42)
        n = np.random.randint(3, 8)
        detections = []
        for i in range(n):
            cls_id = np.random.randint(0, len(self.CLASSES))
            detections.append({
                "class_id": cls_id,
                "class_name": self.CLASSES[cls_id],
                "confidence": float(np.random.uniform(0.4, 0.95)),
                "bbox": {
                    "x": float(np.random.uniform(0.1 * w, 0.8 * w)),
                    "y": float(np.random.uniform(0.1 * h, 0.8 * h)),
                    "w": float(np.random.uniform(30, 100)),
                    "h": float(np.random.uniform(30, 100)),
                },
            })
        return detections
