"""SENTINEL — Detection Celery Tasks"""
from celery_app import celery_app
from loguru import logger

@celery_app.task(name="tasks.detection_tasks.run_detection", bind=True)
def run_detection(self, image_id: str, confidence: float, iou: float):
    logger.info(f"Running detection on image {image_id}")
    return {"image_id": image_id, "status": "completed", "detections": []}
