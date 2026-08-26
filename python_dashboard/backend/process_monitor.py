import psutil
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

class ProcessMonitor:
    def __init__(self):
        self.last_io = {}

    def get_process_metrics(self) -> List[Dict[str, Any]]:
        """Collects and aggregates per-application process metrics."""
        processes = {}
        
        for proc in psutil.process_iter(['pid', 'ppid', 'name', 'cpu_percent', 'memory_info', 'memory_percent', 'num_threads', 'create_time', 'status', 'username']):
            try:
                pinfo = proc.info
                name = pinfo['name']
                pid = pinfo['pid']
                
                if not name:
                    continue
                    
                # Standardize app names (e.g., aggregate multiple Google Chrome processes)
                if 'Google Chrome' in name or 'chrome' in name.lower():
                    app_name = 'Google Chrome'
                elif 'Code' in name or 'code' in name.lower():
                    app_name = 'VS Code'
                elif 'Docker' in name or 'com.docker' in name.lower():
                    app_name = 'Docker'
                elif 'Python' in name or 'python' in name.lower():
                    app_name = 'Python'
                elif 'node' in name.lower():
                    app_name = 'Node.js'
                else:
                    app_name = name

                cpu = pinfo.get('cpu_percent')
                cpu = cpu if cpu is not None else 0.0
                mem_info = pinfo.get('memory_info')
                rss = getattr(mem_info, 'rss', 0) if mem_info else 0
                rss = rss if rss is not None else 0
                vms = getattr(mem_info, 'vms', 0) if mem_info else 0
                vms = vms if vms is not None else 0
                mem_pct = pinfo.get('memory_percent')
                mem_pct = mem_pct if mem_pct is not None else 0.0
                threads = pinfo.get('num_threads')
                threads = threads if threads is not None else 0
                
                try:
                    io_counters = proc.io_counters()
                except (AttributeError, psutil.AccessDenied, NotImplementedError):
                    io_counters = None
                read_bytes = getattr(io_counters, 'read_bytes', 0) if io_counters else 0
                read_bytes = read_bytes if read_bytes is not None else 0
                write_bytes = getattr(io_counters, 'write_bytes', 0) if io_counters else 0
                write_bytes = write_bytes if write_bytes is not None else 0
                
                # Calculate IO delta
                io_key = pid
                last_read, last_write = self.last_io.get(io_key, (read_bytes, write_bytes))
                read_delta = max(0, read_bytes - last_read)
                write_delta = max(0, write_bytes - last_write)
                self.last_io[io_key] = (read_bytes, write_bytes)

                if app_name not in processes:
                    processes[app_name] = {
                        "name": app_name,
                        "pids": [pid],
                        "cpu_percent": cpu,
                        "memory_rss": rss,
                        "memory_vms": vms,
                        "memory_percent": mem_pct,
                        "threads": threads,
                        "disk_read_bytes": read_delta,
                        "disk_write_bytes": write_delta,
                        "status": pinfo.get('status', 'running'),
                        "username": pinfo.get('username', 'unknown')
                    }
                else:
                    processes[app_name]["pids"].append(pid)
                    processes[app_name]["cpu_percent"] += cpu
                    processes[app_name]["memory_rss"] += rss
                    processes[app_name]["memory_vms"] += vms
                    processes[app_name]["memory_percent"] += mem_pct
                    processes[app_name]["threads"] += threads
                    processes[app_name]["disk_read_bytes"] += read_delta
                    processes[app_name]["disk_write_bytes"] += write_delta
            
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
                
        # Clean up last_io for dead processes
        current_pids = set(p.info['pid'] for p in psutil.process_iter(['pid']) if p.info)
        self.last_io = {k: v for k, v in self.last_io.items() if k in current_pids}
        
        return list(processes.values())

    def get_top_processes(self, processes: List[Dict[str, Any]], sort_by: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Sorts and returns the top processes based on a metric."""
        return sorted(processes, key=lambda x: x.get(sort_by, 0), reverse=True)[:limit]
