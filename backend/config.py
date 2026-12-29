"""
SENTINEL — Configuration Management
Pydantic Settings for type-safe configuration from environment variables.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # ─── Application ───
    APP_NAME: str = "SENTINEL"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    SECRET_KEY: str = "sentinel-app-secret-key-change-in-production"
    LOG_LEVEL: str = "info"

    # ─── Database ───
    DATABASE_URL: str = "postgresql+asyncpg://sentinel:sentinel_secure_2024@localhost:5432/sentinel_db"
    SYNC_DATABASE_URL: str = "postgresql://sentinel:sentinel_secure_2024@localhost:5432/sentinel_db"

    # ─── Redis ───
    REDIS_URL: str = "redis://localhost:6379/0"

    # ─── Celery ───
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    # ─── MinIO ───
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "sentinel_admin"
    MINIO_SECRET_KEY: str = "sentinel_minio_2024"
    MINIO_SECURE: bool = False
    MINIO_BUCKET_IMAGERY: str = "imagery"
    MINIO_BUCKET_MODELS: str = "models"
    MINIO_BUCKET_REPORTS: str = "reports"
    MINIO_BUCKET_FUSED: str = "fused-output"

    # ─── MLflow ───
    MLFLOW_TRACKING_URI: str = "http://localhost:5000"

    # ─── GPU / Inference ───
    INFERENCE_DEVICE: str = "cpu"  # "cpu" or "cuda:0"
    DETECTION_MODEL: str = "yolov8x"
    DETECTION_CONFIDENCE: float = 0.25
    DETECTION_IOU_THRESHOLD: float = 0.45
    DETECTION_IMAGE_SIZE: int = 1280

    # ─── Tracking ───
    TRACKING_MAX_AGE: int = 60  # seconds
    TRACKING_MIN_HITS: int = 3
    TRACKING_IOU_THRESHOLD: float = 0.3
    REID_THRESHOLD: float = 0.7
    REID_EMBEDDING_DIM: int = 128

    # ─── Fusion ───
    DEFAULT_FUSION_METHOD: str = "wavelet"
    WAVELET_LEVELS: int = 3
    WAVELET_TYPE: str = "db4"

    # ─── Quality ───
    MIN_IMAGE_QUALITY_SNR: float = 20.0
    MIN_REGISTRATION_ACCURACY: float = 1.0  # pixels

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
