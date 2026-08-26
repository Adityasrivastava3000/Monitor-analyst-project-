import pandas as pd
import numpy as np
from typing import List, Dict, Any
from backend.config import MOVING_AVERAGE_WINDOW

class FeatureEngineering:
    def __init__(self):
        pass

    def generate_features(self, history_data: List[Dict[str, Any]]) -> pd.DataFrame:
        """Converts raw historical payload list to a DataFrame with engineered features."""
        if not history_data:
            return pd.DataFrame()

        # Extract system metrics
        rows = []
        for p in history_data:
            sys = p.get('system', {})
            row = {
                'timestamp': p.get('timestamp'),
                'cpu_util': sys.get('cpu', {}).get('total', 0.0),
                'mem_util': sys.get('memory', {}).get('percent', 0.0),
                'load_avg': sys.get('load', {}).get('1m', 0.0),
                'disk_util': sys.get('disk', {}).get('percent', 0.0)
            }
            rows.append(row)

        df = pd.DataFrame(rows)
        if df.empty:
            return df

        # Pressures
        df['cpu_pressure'] = df['cpu_util'] / 100.0
        df['mem_pressure'] = df['mem_util'] / 100.0
        max_load = df['load_avg'].max()
        df['load_pressure'] = df['load_avg'] / max_load if max_load > 0 else 0

        # Moving Averages
        df['cpu_ma'] = df['cpu_util'].rolling(window=MOVING_AVERAGE_WINDOW, min_periods=1).mean()
        df['mem_ma'] = df['mem_util'].rolling(window=MOVING_AVERAGE_WINDOW, min_periods=1).mean()
        df['load_ma'] = df['load_avg'].rolling(window=MOVING_AVERAGE_WINDOW, min_periods=1).mean()

        # Spikes (Deviation from MA)
        df['cpu_spike'] = (df['cpu_util'] > df['cpu_ma'] * 1.5).astype(int)
        df['mem_spike'] = (df['mem_util'] > df['mem_ma'] * 1.2).astype(int)
        
        # We can select columns used for model
        feature_cols = [
            'cpu_util', 'mem_util', 'load_avg', 
            'cpu_pressure', 'mem_pressure', 'load_pressure',
            'cpu_ma', 'mem_ma', 'load_ma',
            'cpu_spike', 'mem_spike'
        ]
        
        df = df.dropna()
        return df[feature_cols]

    def extract_latest_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Returns the last row of features for scoring."""
        if df.empty:
            return df
        return df.iloc[[-1]]
