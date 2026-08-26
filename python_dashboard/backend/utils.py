def format_bytes(bytes_value: int) -> str:
    """Formats bytes into human readable format (MB, GB, etc.)."""
    if bytes_value == 0:
        return "0 B"
    units = ["B", "KB", "MB", "GB", "TB"]
    unit_index = 0
    size = float(bytes_value)
    
    while size >= 1024.0 and unit_index < len(units) - 1:
        size /= 1024.0
        unit_index += 1
        
    return f"{size:.2f} {units[unit_index]}"

def calculate_health_score(cpu_util: float, mem_util: float, load: float, disk_util: float = 0.0) -> int:
    """Calculates an overall system health score from 0 to 100."""
    # Simple algorithm: penalize high usage
    cpu_score = max(0, 100 - cpu_util)
    mem_score = max(0, 100 - mem_util)
    
    # Load: ideally load should be < cpu cores. Just a simple mapping:
    # 0 = 100, 5 = 50, 10 = 0
    load_score = max(0, 100 - (load * 10))
    disk_score = max(0, 100 - disk_util)
    
    # Weightings
    overall = (cpu_score * 0.4) + (mem_score * 0.3) + (load_score * 0.2) + (disk_score * 0.1)
    return int(overall)
