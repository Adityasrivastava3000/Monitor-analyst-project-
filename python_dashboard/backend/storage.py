import sqlite3
import json
import logging
from collections import deque
from typing import Dict, Any, List
from datetime import datetime
from backend.config import LIVE_BUFFER_MINUTES, DB_FILE

logger = logging.getLogger(__name__)

class Storage:
    def __init__(self):
        # Calculate max elements in deque assuming 1 data point per 5 seconds
        self.max_len = int((LIVE_BUFFER_MINUTES * 60) / 5)
        self.live_data = deque(maxlen=self.max_len)
        self.conn = sqlite3.connect(DB_FILE, check_same_thread=False)
        self._init_db()

    def _init_db(self):
        cursor = self.conn.cursor()
        # System metrics table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                cpu_util REAL,
                mem_util REAL,
                load_avg REAL,
                disk_util REAL,
                net_upload REAL,
                net_download REAL,
                health_score INTEGER
            )
        ''')
        # Anomalies table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS anomalies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                application TEXT,
                metric TEXT,
                anomaly_score REAL,
                severity TEXT,
                reason TEXT
            )
        ''')
        self.conn.commit()

    def insert_system_metric(self, payload: Dict[str, Any]):
        # Add to rolling buffer
        self.live_data.append(payload)

        # Persist to SQLite
        try:
            cursor = self.conn.cursor()
            sys_data = payload.get("system", {})
            cursor.execute('''
                INSERT INTO system_metrics 
                (timestamp, cpu_util, mem_util, load_avg, disk_util, net_upload, net_download, health_score) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                payload.get("timestamp"),
                sys_data.get("cpu", {}).get("total", 0.0),
                sys_data.get("memory", {}).get("percent", 0.0),
                sys_data.get("load", {}).get("1m", 0.0),
                sys_data.get("disk", {}).get("percent", 0.0),
                sys_data.get("network", {}).get("upload_bytes_sec", 0.0),
                sys_data.get("network", {}).get("download_bytes_sec", 0.0),
                sys_data.get("health_score", 100)
            ))
            
            anomaly = payload.get("anomaly", {})
            if anomaly.get("detected"):
                cursor.execute('''
                    INSERT INTO anomalies 
                    (timestamp, application, metric, anomaly_score, severity, reason) 
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    payload.get("timestamp"),
                    anomaly.get("application", "System"),
                    anomaly.get("metric", "Composite"),
                    anomaly.get("score", 0.0),
                    anomaly.get("severity", "HIGH"),
                    anomaly.get("reason", "Detected abnormal behavior")
                ))
            
            self.conn.commit()
        except Exception as e:
            logger.error(f"Error persisting to SQLite: {e}")

    def get_live_data(self) -> List[Dict[str, Any]]:
        return list(self.live_data)

storage = Storage()
