import asyncio
import json
import logging
from datetime import datetime
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from typing import List

from backend.config import COLLECTION_INTERVAL, ML_RETRAIN_INTERVAL_MINUTES
from backend.utils import calculate_health_score
from backend.data_collector import SystemDataCollector
from backend.process_monitor import ProcessMonitor
from backend.gpu_monitor import GPUMonitor
from backend.storage import storage
from backend.ml_pipeline import FeatureEngineering
from backend.models import AnomalyDetector

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="System Anomaly Dashboard")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
sys_collector = SystemDataCollector()
proc_monitor = ProcessMonitor()
gpu_monitor = GPUMonitor()
feature_eng = FeatureEngineering()
anomaly_detector = AnomalyDetector()

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception:
                pass

manager = ConnectionManager()

# Background task for metrics collection
async def collect_metrics_loop():
    logger.info("Started metrics collection loop.")
    train_counter = 0
    # wait a bit before starting
    await asyncio.sleep(2)
    
    while True:
        try:
            timestamp = datetime.now().isoformat()
            
            # Collect metrics
            sys_metrics = sys_collector.get_system_metrics()
            all_procs = proc_monitor.get_process_metrics()
            gpu_metrics = gpu_monitor.get_gpu_metrics()
            
            top_cpu = proc_monitor.get_top_processes(all_procs, 'cpu_percent', 5)
            top_mem = proc_monitor.get_top_processes(all_procs, 'memory_rss', 5)
            
            # Calculate health score
            health = calculate_health_score(
                sys_metrics['cpu']['total'],
                sys_metrics['memory']['percent'],
                sys_metrics['load']['1m'],
                sys_metrics['disk']['percent']
            )
            sys_metrics['health_score'] = health

            # Prepare payload early for feature engineering
            payload = {
                "timestamp": timestamp,
                "system": sys_metrics,
                "gpu": gpu_metrics,
                "top_cpu": top_cpu,
                "top_mem": top_mem,
                "anomaly": {"detected": False, "score": 0.0, "severity": "normal"}
            }

            # Add to rolling store so it can be used for MA
            storage.insert_system_metric(payload)
            
            # ML Pipeline
            live_data = storage.get_live_data()
            features_df = feature_eng.generate_features(live_data)
            
            if not features_df.empty:
                current_feat = feature_eng.extract_latest_features(features_df)
                anomaly_res = anomaly_detector.score(current_feat)
                
                # Attribute process if anomaly detected
                if anomaly_res["detected"]:
                    # Simple heuristic: find highest CPU or Mem process
                    if "CPU" in anomaly_res["reason"] and top_cpu:
                        anomaly_res["application"] = top_cpu[0]["name"]
                    elif "Memory" in anomaly_res["reason"] and top_mem:
                        anomaly_res["application"] = top_mem[0]["name"]
                    else:
                        anomaly_res["application"] = "System"
                        
                payload["anomaly"] = anomaly_res

                # Re-update the payload in storage with the anomaly info if needed
                # (For simplicity, we already inserted, but we can do an update or ignore)
                
            # Broadcast
            await manager.broadcast(json.dumps(payload))
            
            # Retrain model periodically
            train_counter += 1
            if train_counter >= (ML_RETRAIN_INTERVAL_MINUTES * 60 / COLLECTION_INTERVAL):
                logger.info("Retraining ML model...")
                anomaly_detector.train(features_df)
                train_counter = 0

        except Exception as e:
            logger.error(f"Error in collection loop: {e}")
            
        await asyncio.sleep(COLLECTION_INTERVAL)

@app.on_event("startup")
async def startup_event():
    # Attempt initial training if there's existing data? (Skip for now, wait for live data)
    asyncio.create_task(collect_metrics_loop())

@app.get("/api/system")
async def get_system():
    live = storage.get_live_data()
    return live[-1] if live else {}

@app.get("/api/history")
async def get_history():
    return storage.get_live_data()

@app.websocket("/ws/metrics")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# Serve frontend
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
