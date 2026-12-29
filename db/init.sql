-- ============================================================
-- SENTINEL Database Initialization
-- PostgreSQL 16 + PostGIS 3.4 + TimescaleDB
-- ============================================================

-- Enable Extensions
CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis_topology;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================
-- SENSOR MANAGEMENT
-- ============================================================

CREATE TABLE sensors (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    sensor_type VARCHAR(50) NOT NULL CHECK (sensor_type IN (
        'electro_optical', 'infrared', 'sar', 'multispectral',
        'hyperspectral', 'lidar', 'uav_video'
    )),
    platform VARCHAR(255),
    calibration_data JSONB DEFAULT '{}',
    fov_horizontal FLOAT,
    fov_vertical FLOAT,
    resolution_x INTEGER,
    resolution_y INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================
-- IMAGERY
-- ============================================================

CREATE TABLE imagery (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    sensor_id UUID REFERENCES sensors(id) ON DELETE SET NULL,
    filename VARCHAR(512) NOT NULL,
    storage_path VARCHAR(1024) NOT NULL,
    modality VARCHAR(50) NOT NULL,
    acquisition_time TIMESTAMPTZ,
    footprint GEOMETRY(Polygon, 4326),
    gsd FLOAT,
    width INTEGER,
    height INTEGER,
    bands INTEGER DEFAULT 1,
    bit_depth INTEGER DEFAULT 8,
    radiometric_calibrated BOOLEAN DEFAULT FALSE,
    georeferenced BOOLEAN DEFAULT FALSE,
    metadata JSONB DEFAULT '{}',
    quality_metrics JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_imagery_footprint ON imagery USING GIST(footprint);
CREATE INDEX idx_imagery_modality ON imagery(modality);
CREATE INDEX idx_imagery_acquisition ON imagery(acquisition_time);

-- ============================================================
-- FUSION SESSIONS
-- ============================================================

CREATE TABLE fusion_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    fusion_type VARCHAR(50) NOT NULL CHECK (fusion_type IN (
        'wavelet', 'pca', 'laplacian', 'sar_optical',
        'feature_level', 'decision_level'
    )),
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN (
        'pending', 'processing', 'completed', 'failed'
    )),
    parameters JSONB DEFAULT '{}',
    source_image_ids UUID[] NOT NULL,
    result_image_id UUID REFERENCES imagery(id),
    quality_metrics JSONB DEFAULT '{}',
    processing_time_ms INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    completed_at TIMESTAMPTZ
);

-- ============================================================
-- DETECTIONS
-- ============================================================

CREATE TABLE detections (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    image_id UUID REFERENCES imagery(id) ON DELETE CASCADE,
    track_id UUID,
    class_name VARCHAR(100) NOT NULL,
    class_id INTEGER,
    confidence FLOAT NOT NULL CHECK (confidence >= 0 AND confidence <= 1),
    conformal_lower FLOAT,
    conformal_upper FLOAT,
    bbox_x FLOAT NOT NULL,
    bbox_y FLOAT NOT NULL,
    bbox_w FLOAT NOT NULL,
    bbox_h FLOAT NOT NULL,
    geolocation GEOMETRY(Point, 4326),
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    model_version VARCHAR(100),
    threat_score FLOAT CHECK (threat_score >= 0 AND threat_score <= 100),
    threat_features JSONB DEFAULT '{}',
    metadata JSONB DEFAULT '{}'
);

CREATE INDEX idx_detections_geolocation ON detections USING GIST(geolocation);
CREATE INDEX idx_detections_class ON detections(class_name);
CREATE INDEX idx_detections_track ON detections(track_id);
CREATE INDEX idx_detections_timestamp ON detections(timestamp DESC);

-- Make detections a TimescaleDB hypertable for efficient time-range queries
SELECT create_hypertable('detections', 'timestamp', migrate_data => true);

-- ============================================================
-- TRACKS
-- ============================================================

CREATE TABLE tracks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    track_label VARCHAR(100),
    status VARCHAR(20) DEFAULT 'tentative' CHECK (status IN (
        'tentative', 'confirmed', 'occluded', 'lost', 're_identified', 'terminated'
    )),
    class_name VARCHAR(100),
    first_seen TIMESTAMPTZ DEFAULT NOW(),
    last_seen TIMESTAMPTZ DEFAULT NOW(),
    total_detections INTEGER DEFAULT 0,
    last_position GEOMETRY(Point, 4326),
    last_velocity JSONB DEFAULT '{"vx": 0, "vy": 0}',
    appearance_embedding FLOAT[],
    threat_score FLOAT DEFAULT 0,
    metadata JSONB DEFAULT '{}'
);

CREATE INDEX idx_tracks_status ON tracks(status);
CREATE INDEX idx_tracks_last_position ON tracks USING GIST(last_position);

-- ============================================================
-- TRACK STATE HISTORY (TimescaleDB)
-- ============================================================

CREATE TABLE track_states (
    time TIMESTAMPTZ NOT NULL,
    track_id UUID NOT NULL REFERENCES tracks(id) ON DELETE CASCADE,
    position GEOMETRY(Point, 4326),
    velocity JSONB,
    heading FLOAT,
    speed FLOAT,
    bbox JSONB,
    confidence FLOAT,
    sensor_modality VARCHAR(50)
);

SELECT create_hypertable('track_states', 'time');
CREATE INDEX idx_track_states_track ON track_states(track_id, time DESC);

-- ============================================================
-- CHANGE DETECTION EVENTS
-- ============================================================

CREATE TABLE change_events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    pre_image_id UUID REFERENCES imagery(id),
    post_image_id UUID REFERENCES imagery(id),
    change_type VARCHAR(50) CHECK (change_type IN (
        'new_object', 'removed_object', 'structural_damage',
        'vegetation_change', 'earth_disturbance', 'unknown'
    )),
    change_magnitude FLOAT,
    centroid GEOMETRY(Point, 4326),
    boundary GEOMETRY(Polygon, 4326),
    severity VARCHAR(20) DEFAULT 'low' CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    acknowledged BOOLEAN DEFAULT FALSE,
    acknowledged_by VARCHAR(100),
    acknowledged_at TIMESTAMPTZ,
    detected_at TIMESTAMPTZ DEFAULT NOW(),
    metadata JSONB DEFAULT '{}'
);

CREATE INDEX idx_change_centroid ON change_events USING GIST(centroid);
CREATE INDEX idx_change_boundary ON change_events USING GIST(boundary);

-- ============================================================
-- ALERT ZONES
-- ============================================================

CREATE TABLE alert_zones (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    zone_type VARCHAR(50) DEFAULT 'monitoring',
    boundary GEOMETRY(Polygon, 4326) NOT NULL,
    active BOOLEAN DEFAULT TRUE,
    alert_on_change BOOLEAN DEFAULT TRUE,
    alert_on_detection BOOLEAN DEFAULT TRUE,
    detection_classes VARCHAR(100)[],
    created_by VARCHAR(100),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_alert_zones_boundary ON alert_zones USING GIST(boundary);

-- ============================================================
-- ANNOTATIONS (Analyst Workstation)
-- ============================================================

CREATE TABLE annotations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    image_id UUID REFERENCES imagery(id) ON DELETE CASCADE,
    annotation_type VARCHAR(20) CHECK (annotation_type IN ('bbox', 'polygon', 'polyline', 'point')),
    class_name VARCHAR(100),
    geometry GEOMETRY(Geometry, 4326),
    pixel_coordinates JSONB,
    confidence VARCHAR(20) DEFAULT 'medium' CHECK (confidence IN ('low', 'medium', 'high', 'confirmed')),
    notes TEXT,
    analyst_id VARCHAR(100),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_annotations_image ON annotations(image_id);
CREATE INDEX idx_annotations_geometry ON annotations USING GIST(geometry);

-- ============================================================
-- SENSOR TELEMETRY (TimescaleDB)
-- ============================================================

CREATE TABLE sensor_telemetry (
    time TIMESTAMPTZ NOT NULL,
    sensor_id UUID NOT NULL REFERENCES sensors(id) ON DELETE CASCADE,
    latitude FLOAT,
    longitude FLOAT,
    altitude FLOAT,
    heading FLOAT,
    pitch FLOAT,
    roll FLOAT,
    ground_speed FLOAT,
    status VARCHAR(20) DEFAULT 'operational',
    metadata JSONB DEFAULT '{}'
);

SELECT create_hypertable('sensor_telemetry', 'time');

-- ============================================================
-- MODEL EVALUATION RESULTS
-- ============================================================

CREATE TABLE evaluation_results (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    model_name VARCHAR(255) NOT NULL,
    model_version VARCHAR(100),
    evaluation_type VARCHAR(50),
    metrics JSONB NOT NULL,
    dataset_info JSONB DEFAULT '{}',
    evaluated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================
-- MISSION REPORTS
-- ============================================================

CREATE TABLE mission_reports (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title VARCHAR(512) NOT NULL,
    session_start TIMESTAMPTZ,
    session_end TIMESTAMPTZ,
    report_data JSONB NOT NULL DEFAULT '{}',
    pdf_storage_path VARCHAR(1024),
    generated_by VARCHAR(100),
    classification VARCHAR(50) DEFAULT 'UNCLASSIFIED',
    created_at TIMESTAMPTZ DEFAULT NOW()
);
