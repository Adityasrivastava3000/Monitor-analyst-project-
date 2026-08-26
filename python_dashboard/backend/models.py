import logging
from typing import Dict, Any, List
import pandas as pd
from sklearn.ensemble import IsolationForest
from backend.config import ANOMALY_THRESHOLD

logger = logging.getLogger(__name__)

class AnomalyDetector:
    def __init__(self):
        self.model = None
        self.is_trained = False
        self.feature_cols = [
            'cpu_util', 'mem_util', 'load_avg', 
            'cpu_pressure', 'mem_pressure', 'load_pressure',
            'cpu_ma', 'mem_ma', 'load_ma',
            'cpu_spike', 'mem_spike'
        ]

    def train(self, df: pd.DataFrame):
        """Trains the Isolation Forest model on historical data."""
        if df.empty or len(df) < 50:
            logger.info("Not enough data to train model yet.")
            return

        try:
            X = df[self.feature_cols].values
            self.model = IsolationForest(
                n_estimators=100, 
                contamination=1 - ANOMALY_THRESHOLD,
                random_state=42
            )
            self.model.fit(X)
            self.is_trained = True
            logger.info(f"Anomaly model trained on {len(df)} samples.")
        except Exception as e:
            logger.error(f"Error training model: {e}")

    def score(self, current_features: pd.DataFrame) -> Dict[str, Any]:
        """Scores a single observation."""
        if not self.is_trained or self.model is None or current_features.empty:
            return {"detected": False, "score": 0.0, "severity": "normal"}

        try:
            X = current_features[self.feature_cols].values
            # score_samples returns negative anomaly score (lower means more anomalous)
            # In sklearn, values typically range from -1 to 0 (sometimes slightly > 0)
            # We want to normalize this to a 0-1 scale where 1 is highly anomalous.
            raw_scores = self.model.score_samples(X)
            # Normalize approximate range [-1, 0.5] -> [0, 1]
            raw_score = raw_scores[0]
            normalized = max(0, min(1, (-raw_score + 0.5) / 1.5))

            prediction = self.model.predict(X)[0] # -1 for anomaly, 1 for normal

            if prediction == -1:
                if normalized > 0.8:
                    severity = "CRITICAL"
                elif normalized > 0.6:
                    severity = "HIGH"
                else:
                    severity = "MEDIUM"
                    
                # Basic reason inference
                reason = "General abnormal system behavior detected."
                if current_features['cpu_spike'].iloc[0] == 1:
                    reason = "CPU consumption significantly above recent baseline."
                elif current_features['mem_spike'].iloc[0] == 1:
                    reason = "Memory consumption significantly above recent baseline."

                return {
                    "detected": True,
                    "score": round(normalized, 4),
                    "severity": severity,
                    "reason": reason
                }
                
            return {"detected": False, "score": round(normalized, 4), "severity": "normal"}
        except Exception as e:
            logger.error(f"Error scoring features: {e}")
            return {"detected": False, "score": 0.0, "severity": "normal"}
