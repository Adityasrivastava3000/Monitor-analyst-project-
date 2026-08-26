import os

# Collection Settings
COLLECTION_INTERVAL = 5  # seconds

# Storage Settings
LIVE_BUFFER_MINUTES = 120
DATABASE_RETENTION_DAYS = 7
DB_FILE = "system_metrics.db"

# ML Settings
ML_RETRAIN_INTERVAL_MINUTES = 60
ANOMALY_THRESHOLD = 0.95
MOVING_AVERAGE_WINDOW = 5

# System Settings
DEBUG = os.getenv("DEBUG", "False").lower() in ("true", "1", "yes")
