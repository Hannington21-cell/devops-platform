from app.services.ssh import execute_command, SSHResult
from dataclasses import dataclass
from typing import Optional

@dataclass
class ServerMetrics:
    cpu_percent: str
    memory_total: str 
    memory_used: str 
    memory_percent: str 
    disk_total: str 
    disk_used: str 
    disk_percent: str 
    uptime: str 
    success: bool 
    error: str 

def collect_metrics(host: str, port: int, username: str, password: str) -> ServerMetrics:
    # Single command that collects all metrics at once
    command = """
        echo "CPU:$(cat /proc/loadavg | awk '{print $1}')";
        echo "MEM_TOTAL:$(free -m | awk 'NR==2{print $2}')MB";
        echo "MEM_USED:$(free -m | awk 'NR==2{print $3}')MB";
        echo "MEM_PERCENT:$(free | awk 'NR==2{printf "%.1f", $3*100/$2}')%";
        echo "DISK_TOTAL:$(df -h / | awk 'NR==2{print $2}')";
        echo "DISK_USED:$(df -h / | awk 'NR==2{print $3}')";
        echo "DISK_PERCENT:$(df -h / | awk 'NR==2{print $5}')";
        echo "UPTIME:$(uptime -p 2>/dev/null || uptime)"
    """

    result = execute_command(host, port, username, password, command)

    if not result.success and not result.output:
        return ServerMetrics(
            cpu_percent="N/A",
            memory_total="N/A",
            memory_used="N/A",
            memory_percent="N/A",
            disk_total="N/A",
            disk_used="N/A",
            disk_percent="N/A",
            uptime="N/A",
            success=False,
            error=result.error
        )
    
    metrics = {}
    for line in result.output.split("\n"):
        if ":" in line:
            key, _, value = line.partition(":")
            metrics[key.strip()] = value.strip()

    
    return ServerMetrics(
        cpu_percent=metrics.get("CPU","N/A"),
        memory_total=metrics.get("MEM_TOTAL","N/A"),
        memory_used=metrics.get("MEM_USED","N/A"),
        memory_percent=metrics.get("MEM_PERCENT","N/A"),
        disk_total=metrics.get("DISK_TOTAL","N/A"),
        disk_used=metrics.get("DISK_USED","N/A"),
        disk_percent=metrics.get("DISK_PERCENT","N/A"),
        uptime=metrics.get("UPTIME","N/A"),
        success= True,
        error=""
    )