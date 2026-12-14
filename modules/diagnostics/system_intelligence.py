
import platform
import psutil
from datetime import datetime


def collect_system_intelligence(engine):
    """Collect basic system information in read-only mode."""

    try:
        cpu = {
            "physical_cores": psutil.cpu_count(logical=False),
            "logical_cores": psutil.cpu_count(logical=True),
            "usage_percent": psutil.cpu_percent(interval=1)
        }

        memory = psutil.virtual_memory()

        ram = {
            "total_gb": round(memory.total / (1024 ** 3), 2),
            "available_gb": round(memory.available / (1024 ** 3), 2),
            "usage_percent": memory.percent
        }

        disk = psutil.disk_usage("C:\\")

        storage = {
            "total_gb": round(disk.total / (1024 ** 3), 2),
            "free_gb": round(disk.free / (1024 ** 3), 2),
            "usage_percent": disk.percent
        }

        details = {
            "computer_name": platform.node(),
            "operating_system": platform.system(),
            "os_version": platform.version(),
            "architecture": platform.machine(),
            "processor": platform.processor(),
            "cpu": cpu,
            "ram": ram,
            "disk_c": storage,
            "collected_at": datetime.now().isoformat(
                timespec="seconds"
            )
        }

        engine.add_result(
            module="SYSTEM INTELLIGENCE",
            status="PASS",
            message="System information collected successfully",
            details=details
        )

        return details

    except Exception as error:
        engine.add_error("SYSTEM INTELLIGENCE", error)
        return None
