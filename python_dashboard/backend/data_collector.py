import psutil
from typing import Dict, Any

class SystemDataCollector:
    def __init__(self):
        # Initialize psutil to avoid 0.0 values on first call
        psutil.cpu_percent(interval=None)
        self.last_net_io = psutil.net_io_counters()

    def get_system_metrics(self) -> Dict[str, Any]:
        """Collects overall system metrics."""
        # CPU
        cpu_total = psutil.cpu_percent(interval=None)
        cpu_times = psutil.cpu_times_percent(interval=None)
        cpu_user = getattr(cpu_times, 'user', 0.0)
        cpu_sys = getattr(cpu_times, 'system', 0.0)
        cpu_idle = getattr(cpu_times, 'idle', 0.0)
        cpu_cores = psutil.cpu_count(logical=True)

        try:
            cpu_freq = psutil.cpu_freq().current if psutil.cpu_freq() else 0.0
        except Exception:
            cpu_freq = 0.0

        per_core = psutil.cpu_percent(interval=None, percpu=True)

        # Memory
        mem = psutil.virtual_memory()
        swap = psutil.swap_memory()

        # Load
        try:
            load_avg = psutil.getloadavg()
        except Exception:
            load_avg = (0.0, 0.0, 0.0)

        # Disk
        disk = psutil.disk_usage('/')
        disk_io = psutil.disk_io_counters()

        # Network
        current_net_io = psutil.net_io_counters()
        net_upload = current_net_io.bytes_sent - self.last_net_io.bytes_sent
        net_download = current_net_io.bytes_recv - self.last_net_io.bytes_recv
        self.last_net_io = current_net_io

        return {
            "cpu": {
                "total": cpu_total,
                "user": cpu_user,
                "system": cpu_sys,
                "idle": cpu_idle,
                "frequency": cpu_freq,
                "cores": cpu_cores,
                "per_core": per_core
            },
            "memory": {
                "total": mem.total,
                "used": mem.used,
                "available": getattr(mem, 'available', 0),
                "free": getattr(mem, 'free', 0),
                "percent": mem.percent,
                "cached": getattr(mem, 'cached', 0),
                "swap_percent": swap.percent
            },
            "load": {
                "1m": load_avg[0],
                "5m": load_avg[1],
                "15m": load_avg[2]
            },
            "disk": {
                "total": disk.total,
                "used": disk.used,
                "free": disk.free,
                "percent": disk.percent,
                "read_bytes": getattr(disk_io, 'read_bytes', 0),
                "write_bytes": getattr(disk_io, 'write_bytes', 0),
                "read_count": getattr(disk_io, 'read_count', 0),
                "write_count": getattr(disk_io, 'write_count', 0)
            },
            "network": {
                "upload_bytes_sec": net_upload,
                "download_bytes_sec": net_download,
                "total_sent": current_net_io.bytes_sent,
                "total_recv": current_net_io.bytes_recv
            }
        }
