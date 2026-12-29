"""SENTINEL — Training Celery Tasks"""
from celery_app import celery_app
from loguru import logger

@celery_app.task(name="tasks.training_tasks.retrain_detection_model")
def retrain_detection_model():
    logger.info("Nightly model retraining triggered")
    return {"status": "completed", "new_version": "auto"}
