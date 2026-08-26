import platform
import logging

logger = logging.getLogger(__name__)

class GPUMonitor:
    def __init__(self):
        self.os_type = platform.system()
        self.has_nvidia = False
        try:
            # Try to import pynvml for NVIDIA systems
            import pynvml
            pynvml.nvmlInit()
            self.has_nvidia = True
        except Exception:
            pass

    def get_gpu_metrics(self):
        """Collects GPU metrics gracefully."""
        if self.has_nvidia:
            return self._get_nvidia_metrics()
        
        return {
            "supported": False,
            "message": "Per-process GPU monitoring unavailable on this platform.",
            "overall": {},
            "processes": []
        }

    def _get_nvidia_metrics(self):
        try:
            import pynvml
            device_count = pynvml.nvmlDeviceGetCount()
            if device_count == 0:
                return {"supported": False, "message": "No NVIDIA GPUs found."}

            handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
            util_info = pynvml.nvmlDeviceGetUtilizationRates(handle)
            
            try:
                temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
            except:
                temp = 0
                
            try:
                power = pynvml.nvmlDeviceGetPowerUsage(handle) / 1000.0 # Convert mW to W
            except:
                power = 0.0

            overall = {
                "utilization": util_info.gpu,
                "memory_utilization": util_info.memory,
                "memory_used": mem_info.used,
                "memory_total": mem_info.total,
                "temperature": temp,
                "power": power
            }

            # Processes
            processes = []
            try:
                compute_procs = pynvml.nvmlDeviceGetComputeRunningProcesses(handle)
                graphics_procs = pynvml.nvmlDeviceGetGraphicsRunningProcesses(handle)
                
                for p in (compute_procs + graphics_procs):
                    processes.append({
                        "pid": p.pid,
                        "memory_used": p.usedGpuMemory,
                    })
            except Exception as e:
                logger.error(f"Could not get NVML processes: {e}")

            return {
                "supported": True,
                "message": "",
                "overall": overall,
                "processes": processes
            }
        except Exception as e:
            return {"supported": False, "message": f"NVIDIA GPU Error: {e}"}
