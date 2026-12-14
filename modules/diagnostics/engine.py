
from datetime import datetime
from dataclasses import dataclass, asdict
from typing import Any
import platform
import uuid


# ==========================================
# OKU-RUZEN 2.0
# UNIFIED DIAGNOSTIC ENGINE
# ==========================================

@dataclass
class DiagnosticResult:
    module: str
    status: str
    message: str
    details: Any = None
    timestamp: str = ""

    def __post_init__(self):
        if not self.timestamp:
            self.timestamp = datetime.now().isoformat(
                timespec="seconds"
            )

        self.status = self.status.upper()

        allowed = {"PASS", "WARNING", "UNKNOWN", "ERROR"}

        if self.status not in allowed:
            self.status = "UNKNOWN"

    def to_dict(self):
        return asdict(self)


class DiagnosticEngine:

    def __init__(self):
        self.session_id = str(uuid.uuid4())
        self.started_at = datetime.now()
        self.results = []

    def add_result(
        self,
        module,
        status,
        message,
        details=None
    ):
        result = DiagnosticResult(
            module=module,
            status=status,
            message=message,
            details=details
        )

        self.results.append(result)

        return result

    def add_error(self, module, error):
        return self.add_result(
            module=module,
            status="ERROR",
            message="Diagnostic module failed",
            details=str(error)
        )

    def get_summary(self):
        summary = {
            "PASS": 0,
            "WARNING": 0,
            "UNKNOWN": 0,
            "ERROR": 0
        }

        for result in self.results:
            summary[result.status] += 1

        return summary

    def get_report_data(self):
        return {
            "session": {
                "id": self.session_id,
                "started_at": self.started_at.isoformat(
                    timespec="seconds"
                ),
                "finished_at": datetime.now().isoformat(
                    timespec="seconds"
                ),
                "platform": platform.platform()
            },
            "computer": {
                "name": platform.node(),
                "operating_system": platform.platform(),
                "processor": platform.processor()
            },
            "audit": {
                "version": "2.0.0",
                "mode": "READ-ONLY DIAGNOSTICS"
            },
            "sections": [
                {
                    "name": result.module,
                    "status": result.status,
                    "details": result.message
                }
                for result in self.results
            ],
            "findings": [],
            "summary": self.get_summary()
        }

    def clear(self):
        self.results.clear()
