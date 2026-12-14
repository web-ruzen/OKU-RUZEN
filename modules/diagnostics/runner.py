
from datetime import datetime
import traceback

from modules.diagnostics.engine import DiagnosticEngine
from modules.diagnostics.system_intelligence import collect_system_intelligence

from modules.diagnostics.event_logs import get_event_logs
from modules.diagnostics.scheduled_tasks import get_scheduled_tasks
from modules.diagnostics.services import get_services
from modules.diagnostics.startup import get_startup_items
from modules.diagnostics.correlation import correlate_findings
from modules.diagnostics.game_remnants import get_game_remnants


# ==========================================
# OKU-RUZEN 2.0
# UNIFIED DIAGNOSTIC RUNNER
# ==========================================


def detect_status(data):
    """Diagnostika natijasining umumiy holatini aniqlash."""

    if not isinstance(data, dict):
        return "PASS" if data is not None else "UNKNOWN"

    status = str(data.get("status", "")).upper()

    if status in ("PASS", "SUCCESS", "OK", "COMPLETED"):
        return "PASS"

    if status in ("WARNING", "WARN"):
        return "WARNING"

    if status in ("ERROR", "FAILED", "FAIL"):
        return "ERROR"

    if status == "UNKNOWN":
        return "UNKNOWN"

    if data.get("success") is True:
        return "PASS"

    if data.get("success") is False:
        return "WARNING"

    if data.get("warnings"):
        return "WARNING"

    return "PASS"


def run_module(engine, name, function, *args, **kwargs):
    """Modulni xavfsiz ishga tushiradi."""

    print(f"\n[RUNNING] {name}")

    try:
        data = function(*args, **kwargs)
        status = detect_status(data)

        message = (
            data.get("message", "Diagnostic completed")
            if isinstance(data, dict)
            else "Diagnostic completed"
        )

        engine.add_result(
            module=name,
            status=status,
            message=str(message),
            details=data
        )

        print(f"[{status}] {name}")

        return data

    except Exception as error:
        engine.add_error(name, error)

        print(f"[ERROR] {name}: {error}")
        traceback.print_exc()

        return None


def extract_records(data, preferred_keys=()):
    """
    Natijalar ichidan yozuvlar ro'yxatini topadi.
    Modul natijasi dict yoki list bo'lishi mumkin.
    """

    if isinstance(data, list):
        return data

    if not isinstance(data, dict):
        return []

    # Avval kutilayotgan kalitlarni tekshirish
    for key in preferred_keys:
        value = data.get(key)

        if isinstance(value, list):
            return value

        if isinstance(value, dict):
            records = extract_records(value, preferred_keys)
            if records:
                return records

    # Keyin ichki qiymatlarni tekshirish
    for value in data.values():
        if isinstance(value, list):
            return value

        if isinstance(value, dict):
            records = extract_records(value, preferred_keys)
            if records:
                return records

    return []


def normalize_records(records, record_type):
    """
    Correlation moduliga kerakli yozuv formatini tayyorlaydi.
    """

    normalized = []

    for item in records:

        if isinstance(item, dict):
            normalized.append(item)
            continue

        if isinstance(item, str):

            if record_type == "startup":
                normalized.append({
                    "name": item,
                    "command": item
                })

            elif record_type == "services":
                normalized.append({
                    "display_name": item,
                    "path": item
                })

            elif record_type == "scheduled_tasks":
                normalized.append({
                    "name": item,
                    "actions": item
                })

    return normalized


def run_advanced_diagnostics():

    engine = DiagnosticEngine()
    collected = {}

    print("\n")
    print("=" * 60)
    print("       OKU-RUZEN ADVANCED DIAGNOSTIC SYSTEM")
    print("=" * 60)

    # 01. SYSTEM INTELLIGENCE
    print("\n[RUNNING] SYSTEM INTELLIGENCE")

    try:
        system_data = collect_system_intelligence(engine)

        collected["system_intelligence"] = system_data

        print("[COMPLETE] SYSTEM INTELLIGENCE")

    except Exception as error:
        engine.add_error("System Intelligence", error)

        collected["system_intelligence"] = None

        print(f"[ERROR] SYSTEM INTELLIGENCE: {error}")
        traceback.print_exc()

    # 02. EVENT LOG ANALYSIS
    collected["event_logs"] = run_module(
        engine,
        "Event Log Analysis",
        get_event_logs,
        hours=72,
        limit=50
    )

    # 03. SCHEDULED TASKS AUDIT
    collected["scheduled_tasks"] = run_module(
        engine,
        "Scheduled Tasks Audit",
        get_scheduled_tasks,
        limit=200
    )

    # 04. SERVICES ANALYSIS
    collected["services"] = run_module(
        engine,
        "Services Analysis",
        get_services,
        limit=500
    )

    # 05. STARTUP AUDIT
    collected["startup"] = run_module(
        engine,
        "Startup Audit",
        get_startup_items
    )

    # 06. GAME REMNANTS FORENSICS
    collected["game_remnants"] = run_module(
        engine,
        "Game Remnants Forensics",
        get_game_remnants
    )

    # 07. CROSS-EVENT CORRELATION
    print("\n[RUNNING] Cross-Event Correlation")

    try:

        scheduled_records = extract_records(
            collected.get("scheduled_tasks"),
            ("tasks", "scheduled_tasks", "items", "results", "records", "data")
        )

        service_records = extract_records(
            collected.get("services"),
            ("services", "items", "results", "records", "data")
        )

        startup_records = extract_records(
            collected.get("startup"),
            ("startup_items", "startup", "items", "results", "entries", "records", "data")
        )

        scheduled_records = normalize_records(
            scheduled_records,
            "scheduled_tasks"
        )

        service_records = normalize_records(
            service_records,
            "services"
        )

        startup_records = normalize_records(
            startup_records,
            "startup"
        )

        print(
            "[DEBUG] Records:",
            len(scheduled_records),
            len(service_records),
            len(startup_records)
        )

        correlation_data = correlate_findings(
            scheduled_tasks=scheduled_records,
            services=service_records,
            startup_items=startup_records
        )

        collected["correlation"] = correlation_data

        engine.add_result(
            module="Cross-Event Correlation",
            status="PASS",
            message="Cross-event correlation completed",
            details=correlation_data
        )

        print("[COMPLETE] Cross-Event Correlation")

    except Exception as error:

        collected["correlation"] = None

        engine.add_error(
            "Cross-Event Correlation",
            error
        )

        print(f"[ERROR] Cross-Event Correlation: {error}")
        traceback.print_exc()

    # 08. MANUAL / OPTIONAL DIAGNOSTICS
    optional_modules = {
        "System Integrity": (
            "Not automatically executed. Available in Deep Forensic Diagnostics."
        ),
        "Digital Signature Audit": (
            "Requires a selected file path."
        ),
        "Timeline Analysis": (
            "Requires selected files or folders."
        )
    }

    for name, explanation in optional_modules.items():

        engine.add_result(
            module=name,
            status="UNKNOWN",
            message=explanation
        )

    # ==========================================
    # REPORT DATA
    # ==========================================

    report_data = engine.get_report_data()

    report_data["results"] = [
        result.to_dict()
        for result in engine.results
    ]

    report_data["sections"] = [
        {
            "name": result.module,
            "status": result.status,
            "details": result.message,
            "timestamp": result.timestamp
        }
        for result in engine.results
    ]

    report_data["findings"] = [
        result.to_dict()
        for result in engine.results
        if result.status in ("WARNING", "ERROR")
    ]

    report_data["collected_data"] = collected

    # ==========================================
    # FINAL SUMMARY
    # ==========================================

    summary = engine.get_summary()

    print("\n")
    print("=" * 60)
    print("             DIAGNOSTIC SUMMARY")
    print("=" * 60)

    for status, count in summary.items():
        print(f"{status:<12}: {count}")

    print("=" * 60)
    print("[COMPLETE] ADVANCED DIAGNOSTIC SYSTEM")

    return report_data
