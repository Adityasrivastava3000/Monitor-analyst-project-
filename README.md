# System Monitoring & Anomaly Detection Dashboard

A production-ready, real-time system monitoring and machine learning anomaly detection platform. 

This project evolved from an R/Shiny CSV-based prototype into a highly scalable Python backend utilizing **FastAPI**, **WebSockets**, and a sleek **Glassmorphism web interface** built with pure HTML/CSS/JS.

---

## 🏗️ Architecture

The system is designed for low-latency, real-time metrics streaming without relying on heavy disk I/O. 

```text
Operating System (macOS/Linux/Windows)
        ↓
Python Data Collector (psutil)
        ↓
In-Memory Rolling Store (Fast Deque) ↔ SQLite (Historical Storage)
        ↓
Feature Engineering (pandas)
        ↓
Machine Learning Anomaly Detection (scikit-learn IsolationForest)
        ↓
FastAPI Backend
        ↓
WebSocket Stream (real-time pushes)
        ↓
Modern Web Dashboard (Chart.js / Vanilla JS)
```

### Core Technologies
* **Backend**: Python 3.9+, FastAPI, Uvicorn, WebSockets
* **Metrics Engine**: `psutil` (cross-platform OS telemetry)
* **Machine Learning**: `scikit-learn` (Isolation Forest), `pandas`, `numpy`
* **Storage**: In-memory `collections.deque` (live data) + `SQLite3` (persistent history)
* **Frontend**: HTML5, CSS3 (Glassmorphism, Dark-mode), Vanilla JavaScript, Chart.js

---

## ✨ Features

### 1. Granular System Telemetry
- **CPU**: Total utilization, per-core load, user vs. system time.
- **Memory**: RAM usage, swap space, caching.
- **Disk & Network**: I/O read/write speeds, network traffic delta.
- **GPU**: Graceful fallback capabilities for NVIDIA/native OS integrations where supported.

### 2. Per-Process Attribution
Unlike standard task managers, this dashboard tracks individual applications (e.g., Google Chrome, Docker, VS Code) and aggregates their child processes. 
- Tracks CPU %, Memory RSS, Thread counts, and Disk I/O per application.
- Sorts and ranks the top resource consumers in real-time.

### 3. Machine Learning Anomaly Detection
- **Dynamic Feature Engineering**: Computes rolling moving averages (MA) and standard deviation spikes over a rolling window.
- **Isolation Forest**: Continuously evaluates current system state against historical baselines to detect unusual behavior (e.g., unexpected memory leaks or rogue CPU spikes).
- **Severity Scoring**: Anomalies are flagged with scores and severity levels (MEDIUM, HIGH, CRITICAL).

### 4. Zero-Framework Frontend
- **Real-Time WebSockets**: 60 FPS chart updates without HTTP polling.
- **Aesthetic UI**: Premium dark mode, frosted glass panels (glassmorphism), and dynamic micro-animations.

---

## 🚀 Installation & Usage

### Prerequisites
- Python 3.9+
- Git

### 1. Clone the repository
```bash
git clone https://github.com/Adityasrivastava3000/Monitor-analyst-project-.git
cd Monitor-analyst-project-
```

### 2. Setup Virtual Environment
```bash
cd python_dashboard
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install fastapi uvicorn psutil pandas numpy scikit-learn websockets pytest
```

### 4. Run the Server
Ensure you are in the `python_dashboard` directory and run:
```bash
export PYTHONPATH=$(pwd)
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```
*(Note: If port 8000 is occupied, change the port flag to 8001)*

### 5. Access the Dashboard
Open your favorite web browser and navigate to:
**http://localhost:8000**

---

## 📂 Repository Structure

```text
python_dashboard/
├── backend/
│   ├── main.py              # FastAPI app & WebSocket manager
│   ├── config.py            # Global constants & tuning parameters
│   ├── data_collector.py    # psutil wrapper for system metrics
│   ├── process_monitor.py   # Per-application aggregation logic
│   ├── gpu_monitor.py       # OS-aware GPU telemetry
│   ├── ml_pipeline.py       # pandas feature engineering
│   ├── models.py            # scikit-learn IsolationForest logic
│   ├── storage.py           # In-memory buffer + SQLite
│   └── utils.py             # Formatting and health scores
├── frontend/
│   ├── index.html           # Dashboard DOM structure
│   ├── style.css            # Dark mode & glassmorphism CSS
│   └── app.js               # WebSocket parser & Chart.js logic
└── tests/                   # pytest unit test suites
```

---
*Developed as a high-performance Python migration of a legacy R/Shiny prototype.*
