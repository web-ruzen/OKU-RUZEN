
import os
from datetime import datetime


def normalize_path(value):
    if not value:
        return ""

    value = os.path.expandvars(str(value).strip())
    value = value.strip('"').strip("'")
    value = os.path.normpath(value)

    return value.lower()


def correlate_findings(
    scheduled_tasks=None,
    services=None,
    startup_items=None
):
    scheduled_tasks = scheduled_tasks or []
    services = services or []
    startup_items = startup_items or []

    findings = []

    # Startup yozuvlaridagi manzillar
    startup_paths = {}

    for item in startup_items:
        path = normalize_path(item.get("command", ""))

        if path:
            startup_paths.setdefault(path, []).append(
                item.get("name", "Unknown")
            )

    # Scheduled Tasks bilan solishtirish
    for task in scheduled_tasks:
        action = task.get("actions", "")
        path = normalize_path(action)

        if not path:
            continue

        for startup_path, names in startup_paths.items():
            if startup_path in path or path in startup_path:
                findings.append({
                    "type": "SCHEDULED_TASK_STARTUP_MATCH",
                    "task": task.get("name", "Unknown"),
                    "startup_entries": names,
                    "matched_path": startup_path,
                    "interpretation": (
                        "Scheduled Task va Startup yozuvlarida "
                        "o'xshash manzil topildi."
                    ),
                    "risk": "REVIEW"
                })

    # Services bilan solishtirish
    for service in services:
        service_path = normalize_path(service.get("path", ""))

        if not service_path:
            continue

        for startup_path, names in startup_paths.items():
            if startup_path in service_path or service_path in startup_path:
                findings.append({
                    "type": "SERVICE_STARTUP_MATCH",
                    "service": service.get(
                        "display_name", "Unknown"
                    ),
                    "startup_entries": names,
                    "matched_path": startup_path,
                    "interpretation": (
                        "Service va Startup yozuvlarida "
                        "o'xshash manzil topildi."
                    ),
                    "risk": "REVIEW"
                })

    return {
        "status": "success",
        "checked_at": datetime.now().isoformat(
            timespec="seconds"
        ),
        "total_matches": len(findings),
        "findings": findings,
        "note": (
            "Moslik xavf yoki zararli faoliyat isboti emas. "
            "Natijalar qo'lda tekshirilishi kerak."
        )
    }
