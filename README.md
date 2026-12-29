# SENTINEL WMS

## Decision-Oriented Waste Monitoring System for Smart Cities

A full-stack, enterprise-grade platform designed for municipal waste management operations. SENTINEL WMS ingests heterogeneous IoT sensor data (ultrasonic fill sensors, weight pads, CCTV cameras, GPS trackers), processes them through a multi-tier data fusion pipeline, runs deep learning-based waste classification and overflow prediction, and delivers a unified operational picture through a highly interactive geospatially aware dashboard.

**Designed for Smart City deployments. Real-time decision support for municipal authorities.**

---

## 🌟 Key Features

### 1. Multi-Modal Data Fusion Engine
* **IoT + CCTV Fusion**: Combines ultrasonic fill-level data with visual confirmation from CCTV cameras.
* **Multi-Sensor Consensus**: Weighted voting across ultrasonic, weight, and environmental sensors for accurate fill estimation.
* **GPS + Schedule Correlation**: Validates collection compliance by correlating truck GPS data with planned routes.
* **Weather Correlation**: Adjusts fill-rate predictions based on weather patterns, seasonal trends, and local events.

### 2. AI-Powered Waste Intelligence
* **Waste Classification**: YOLOv8-based classifier for organic, recyclable, hazardous, general, and e-waste categories.
* **Overflow Prediction**: LSTM time-series model with 6-hour lookahead for proactive dispatch.
* **Route Optimization**: Reinforcement learning engine optimizing fuel consumption and collection time.
* **Illegal Dump Detection**: CCTV-based YOLO model for detecting unauthorized dumping events.

### 3. Interactive Decision Support Dashboard
* **City Waste Map**: Color-coded bin markers by fill level, live truck tracking, zone overlays, powered by OpenLayers.
* **Decision Board**: Real-time overflow risk scoring with AI-driven risk factor decomposition and action recommendations.
* **Waste Analytics**: Zone comparison, fill-level trends, waste composition analysis, and collection activity logs.
* **Municipal Reports**: Automated PDF report generation with compliance scores, collection summaries, and trend analysis.

---

## ⚙️ Operational Workflow

SENTINEL WMS operates autonomously, processing raw IoT telemetry into actionable waste management intelligence:

1. **Data Ingestion & Triage**
   * IoT sensor streams (ultrasonic, weight, environmental) are routed to the API Gateway.
   * `FastAPI` queues the payloads into `Redis`, organizing them by zone, priority, and sensor type.

2. **Data Fusion & Validation**
   * `Celery` workers pick up sensor readings and cross-validate across modalities.
   * Fill levels are confirmed via multi-sensor consensus and CCTV visual verification.

3. **AI Analysis Pipeline**
   * Deep Learning models run waste classification, overflow prediction, and anomaly detection.
   * Route optimization engine generates fuel-efficient collection schedules.

4. **Decision Support & Action**
   * Overflow risk scores are computed using XGBoost with factor decomposition.
   * Action recommendations (dispatch, redistribute, increase frequency) are generated.

5. **Dissemination & Reporting**
   * Processed data is persisted into `PostgreSQL` and object storage (`MinIO`).
   * The `React`/`Zustand` frontend reflects current state on the city waste map with dynamic indicators.

---

## 🛠️ Installation Guide

### Prerequisites
- Operating System: Windows, Linux, or macOS
- Software: `Git`, `Node.js 18+`, `Python 3.10+`
- Optional: `Docker` and `Docker Compose` for full-stack deployment

### Quick Start (Frontend Only)

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173) in your browser.

### Full Stack (Docker)

```bash
cp .env.example .env
docker compose up --build -d
```

Access the dashboard at [http://localhost:3000](http://localhost:3000).

### Local Development (Backend)

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

---

## Architecture Stack

| Layer | Technology |
|-------|-----------|
| **AI/ML** | PyTorch 2.x + ONNX Runtime |
| **Data Processing** | OpenCV 4.9 + NumPy + Pandas |
| **API & Auth** | FastAPI + Pydantic v2 |
| **Task Queue** | Celery 5.x + Redis 7 |
| **Database** | PostgreSQL 16 + PostGIS 3.4 + TimescaleDB |
| **Object Storage** | MinIO |
| **ML Lifecycle** | MLflow 2.x |
| **Frontend Platform** | React 19 + Vite |
| **State Management** | Zustand |
| **Geospatial Mapping** | OpenLayers 10 |
| **Charts & Analytics** | Recharts |

---

## License

**Proprietary Software** — Restricted for Municipal / Official Use Only. All rights reserved.
