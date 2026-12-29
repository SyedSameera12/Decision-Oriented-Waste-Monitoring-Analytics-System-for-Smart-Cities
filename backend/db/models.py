"""
SENTINEL — SQLAlchemy ORM Models
Full data model for detections, tracks, imagery, annotations, and more.
"""

from sqlalchemy import (
    Column, String, Integer, Float, Boolean, Text, DateTime,
    ForeignKey, ARRAY, func
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from geoalchemy2 import Geometry
from db.database import Base
import uuid


class Sensor(Base):
    __tablename__ = "sensors"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    sensor_type = Column(String(50), nullable=False)
    platform = Column(String(255))
    calibration_data = Column(JSONB, default={})
    fov_horizontal = Column(Float)
    fov_vertical = Column(Float)
    resolution_x = Column(Integer)
    resolution_y = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class Imagery(Base):
    __tablename__ = "imagery"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sensor_id = Column(UUID(as_uuid=True), ForeignKey("sensors.id", ondelete="SET NULL"))
    filename = Column(String(512), nullable=False)
    storage_path = Column(String(1024), nullable=False)
    modality = Column(String(50), nullable=False)
    acquisition_time = Column(DateTime(timezone=True))
    footprint = Column(Geometry("POLYGON", srid=4326))
    gsd = Column(Float)
    width = Column(Integer)
    height = Column(Integer)
    bands = Column(Integer, default=1)
    bit_depth = Column(Integer, default=8)
    radiometric_calibrated = Column(Boolean, default=False)
    georeferenced = Column(Boolean, default=False)
    metadata_ = Column("metadata", JSONB, default={})
    quality_metrics = Column(JSONB, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class FusionSession(Base):
    __tablename__ = "fusion_sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    fusion_type = Column(String(50), nullable=False)
    status = Column(String(20), default="pending")
    parameters = Column(JSONB, default={})
    source_image_ids = Column(ARRAY(UUID(as_uuid=True)), nullable=False)
    result_image_id = Column(UUID(as_uuid=True), ForeignKey("imagery.id"))
    quality_metrics = Column(JSONB, default={})
    processing_time_ms = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))


class Detection(Base):
    __tablename__ = "detections"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    image_id = Column(UUID(as_uuid=True), ForeignKey("imagery.id", ondelete="CASCADE"))
    track_id = Column(UUID(as_uuid=True))
    class_name = Column(String(100), nullable=False)
    class_id = Column(Integer)
    confidence = Column(Float, nullable=False)
    conformal_lower = Column(Float)
    conformal_upper = Column(Float)
    bbox_x = Column(Float, nullable=False)
    bbox_y = Column(Float, nullable=False)
    bbox_w = Column(Float, nullable=False)
    bbox_h = Column(Float, nullable=False)
    geolocation = Column(Geometry("POINT", srid=4326))
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    model_version = Column(String(100))
    threat_score = Column(Float)
    threat_features = Column(JSONB, default={})
    metadata_ = Column("metadata", JSONB, default={})


class Track(Base):
    __tablename__ = "tracks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    track_label = Column(String(100))
    status = Column(String(20), default="tentative")
    class_name = Column(String(100))
    first_seen = Column(DateTime(timezone=True), server_default=func.now())
    last_seen = Column(DateTime(timezone=True), server_default=func.now())
    total_detections = Column(Integer, default=0)
    last_position = Column(Geometry("POINT", srid=4326))
    last_velocity = Column(JSONB, default={"vx": 0, "vy": 0})
    appearance_embedding = Column(ARRAY(Float))
    threat_score = Column(Float, default=0)
    metadata_ = Column("metadata", JSONB, default={})


class TrackState(Base):
    __tablename__ = "track_states"

    time = Column(DateTime(timezone=True), primary_key=True, server_default=func.now())
    track_id = Column(UUID(as_uuid=True), ForeignKey("tracks.id", ondelete="CASCADE"), primary_key=True)
    position = Column(Geometry("POINT", srid=4326))
    velocity = Column(JSONB)
    heading = Column(Float)
    speed = Column(Float)
    bbox = Column(JSONB)
    confidence = Column(Float)
    sensor_modality = Column(String(50))


class ChangeEvent(Base):
    __tablename__ = "change_events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    pre_image_id = Column(UUID(as_uuid=True), ForeignKey("imagery.id"))
    post_image_id = Column(UUID(as_uuid=True), ForeignKey("imagery.id"))
    change_type = Column(String(50))
    change_magnitude = Column(Float)
    centroid = Column(Geometry("POINT", srid=4326))
    boundary = Column(Geometry("POLYGON", srid=4326))
    severity = Column(String(20), default="low")
    acknowledged = Column(Boolean, default=False)
    acknowledged_by = Column(String(100))
    acknowledged_at = Column(DateTime(timezone=True))
    detected_at = Column(DateTime(timezone=True), server_default=func.now())
    metadata_ = Column("metadata", JSONB, default={})


class AlertZone(Base):
    __tablename__ = "alert_zones"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    zone_type = Column(String(50), default="monitoring")
    boundary = Column(Geometry("POLYGON", srid=4326), nullable=False)
    active = Column(Boolean, default=True)
    alert_on_change = Column(Boolean, default=True)
    alert_on_detection = Column(Boolean, default=True)
    detection_classes = Column(ARRAY(String(100)))
    created_by = Column(String(100))
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Annotation(Base):
    __tablename__ = "annotations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    image_id = Column(UUID(as_uuid=True), ForeignKey("imagery.id", ondelete="CASCADE"))
    annotation_type = Column(String(20))
    class_name = Column(String(100))
    geometry = Column(Geometry("GEOMETRY", srid=4326))
    pixel_coordinates = Column(JSONB)
    confidence = Column(String(20), default="medium")
    notes = Column(Text)
    analyst_id = Column(String(100))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class SensorTelemetry(Base):
    __tablename__ = "sensor_telemetry"

    time = Column(DateTime(timezone=True), primary_key=True, server_default=func.now())
    sensor_id = Column(UUID(as_uuid=True), ForeignKey("sensors.id", ondelete="CASCADE"), primary_key=True)
    latitude = Column(Float)
    longitude = Column(Float)
    altitude = Column(Float)
    heading = Column(Float)
    pitch = Column(Float)
    roll = Column(Float)
    ground_speed = Column(Float)
    status = Column(String(20), default="operational")
    metadata_ = Column("metadata", JSONB, default={})


class EvaluationResult(Base):
    __tablename__ = "evaluation_results"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    model_name = Column(String(255), nullable=False)
    model_version = Column(String(100))
    evaluation_type = Column(String(50))
    metrics = Column(JSONB, nullable=False)
    dataset_info = Column(JSONB, default={})
    evaluated_at = Column(DateTime(timezone=True), server_default=func.now())


class MissionReport(Base):
    __tablename__ = "mission_reports"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(512), nullable=False)
    session_start = Column(DateTime(timezone=True))
    session_end = Column(DateTime(timezone=True))
    report_data = Column(JSONB, nullable=False, default={})
    pdf_storage_path = Column(String(1024))
    generated_by = Column(String(100))
    classification = Column(String(50), default="UNCLASSIFIED")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
