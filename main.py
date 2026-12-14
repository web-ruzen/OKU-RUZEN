
import os
import sys
import time
import random
import shutil
import platform

from modules.diagnostics.runner import run_advanced_diagnostics
from modules.reports.generator import generate_json_report, generate_pdf_report

from datetime import datetime

import psutil

from pyfiglet import Figlet
from colorama import init, Fore, Style

from modules.applications import get_installed_applications
from modules.security import get_security_checks

# DEEP FORENSIC DIAGNOSTICS MODULES
from modules.diagnostics.event_logs import get_event_logs
from modules.diagnostics.scheduled_tasks import get_scheduled_tasks
from modules.diagnostics.services import get_services
from modules.diagnostics.startup import get_startup_items
from modules.diagnostics.integrity import get_system_integrity
from modules.diagnostics.signatures import check_digital_signature
from modules.diagnostics.timeline import get_file_timeline
from modules.diagnostics.correlation import correlate_findings
from modules.diagnostics.game_remnants import get_game_remnants


init(autoreset=True)

RED = Fore.RED
WHITE = Fore.WHITE
GRAY = Fore.LIGHTBLACK_EX
GREEN = Fore.LIGHTGREEN_EX
YELLOW = Fore.YELLOW

WIDTH = 62


# ==========================================
# BASIC UI
# ==========================================

def terminal_size():
    return shutil.get_terminal_size((100, 30))


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def line():
    width = min(max(terminal_size().columns - 4, 10), WIDTH)
    print(RED + "  " + "━" * width)


def centered(text, color=WHITE):
    width = terminal_size().columns
    print(color + text.center(width))


def pause():
    input(GRAY + "\n  Press ENTER to continue...")



def show_logo():
    width = terminal_size().columns

    font = Figlet(font="standard")
    logo = font.renderText("OKU-RUZEN")

    print()

    for row in logo.rstrip("\n").splitlines():
        print(RED + Style.NORMAL + row.center(width))

    print()

    centered("PROFESSIONAL IT AUDIT PLATFORM", RED)
    centered("CREATED BY OZODBEK KOMILOV / IN 2026", GRAY)

    print()


def show_header():
    clear()
    show_logo()

    line()

    centered("SYSTEM INITIALIZATION", RED)
    print()

    status("CORE SYSTEM", "READY", GREEN)
    status("DIAGNOSTICS MODULES", "READY", GREEN)
    status("AUDIT ENGINE", "READY", GREEN)
    status("REPORT ENGINE", "INITIALIZING", YELLOW)

    print()
    line()



def status(label, state, detail=""):
    colors = {
        "FOUND": GREEN,
        "NOT FOUND": GRAY,
        "WARNING": YELLOW,
        "UNKNOWN": RED
    }

    color = colors.get(state, WHITE)

    print(color + f"  [{state:<9}] " + WHITE + label)

    if detail:
        print(GRAY + f"             {detail}")


def progress(label, seconds=1.0):
    print(WHITE + f"\n  {label}")

    steps = 30
    start = time.time()

    for i in range(steps + 1):
        percent = int(i / steps * 100)
        filled = int(i / steps * 32)

        bar = "█" * filled + "░" * (32 - filled)
        elapsed = time.time() - start

        print(
            RED + f"\r  [{bar}] {percent:3d}%"
            + GRAY + f"  {elapsed:.1f}s",
            end="",
            flush=True
        )

        time.sleep(seconds / steps)

    print()


def run_safely(function):
    try:
        return function()

    except KeyboardInterrupt:
        print(YELLOW + "\n  [WARNING] Operation interrupted.")
        return None

    except Exception as error:
        print(RED + f"\n  [ERROR] {error}")
        return None


def print_section(title):
    print(RED + f"\n  {title}")
    line()


def print_record(label, value):
    print(WHITE + f"  {label:<20}: " + GRAY + str(value))


# ==========================================
# INTRO
# ==========================================

def intro():
    clear()
    show_logo()
    line()

    print(WHITE + "\n  ABOUT THIS SYSTEM")

    print(GRAY + "  OKU-RUZEN is a portable computer audit system.")
    print(GRAY + "  It provides transparent device information,")
    print(GRAY + "  application inventory and Windows diagnostics.")
    print(GRAY + "  All forensic modules operate in read-only mode.")

    line()

    centered("PRESS ENTER TO SIGN IN", RED)
    centered("AUTHORIZED ACCESS ONLY", GRAY)

    input()


# ==========================================
# MATRIX RAIN
# ==========================================

def matrix_rain():
    clear()

    width = min(terminal_size().columns, 110)
    height = min(terminal_size().lines - 1, 35)

    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789@#$%&*"

    drops = [
        random.randint(0, height)
        for _ in range(width)
    ]

    print("\033[?25l", end="")

    try:
        for frame in range(65):

            screen = [
                [" " for _ in range(width)]
                for _ in range(height)
            ]

            for col in range(width):
                row = drops[col]

                if 0 <= row < height:
                    screen[row][col] = random.choice(chars)

                for trail in range(1, 4):
                    previous = row - trail

                    if 0 <= previous < height:
                        if random.random() < 0.7:
                            screen[previous][col] = random.choice(chars)

                drops[col] += random.choice([0, 1, 1, 1])

                if drops[col] >= height:
                    drops[col] = random.randint(-height, 0)

            print("\033[H", end="")

            for row in screen:
                print(RED + "".join(row))

            time.sleep(0.06)

    finally:
        print("\033[?25h", end="")

    time.sleep(0.4)
    clear()


# ==========================================
# 01 - COMPUTER INFORMATION
# ==========================================

def computer_information():
    clear()
    show_header()

    print_section("COMPUTER INFORMATION")

    started = time.time()

    progress("Collecting device information")

    checks = []

    try:
        checks.append(
            ("Computer name", "FOUND", platform.node())
        )
    except Exception:
        checks.append(
            ("Computer name", "UNKNOWN", "Could not read")
        )

    try:
        checks.append((
            "Operating system",
            "FOUND",
            f"{platform.system()} {platform.release()}"
        ))
    except Exception:
        checks.append(
            ("Operating system", "UNKNOWN", "Could not read")
        )

    try:
        memory = psutil.virtual_memory()
        ram = round(memory.total / (1024 ** 3), 2)

        checks.append(
            ("Installed RAM", "FOUND", f"{ram} GB")
        )
    except Exception:
        checks.append(
            ("Installed RAM", "UNKNOWN", "Could not read")
        )

    try:
        disk = psutil.disk_usage("C:\\")
        free = round(disk.free / (1024 ** 3), 2)

        checks.append(
            ("C drive free space", "FOUND", f"{free} GB")
        )
    except Exception:
        checks.append(
            ("C drive free space", "UNKNOWN", "Could not read")
        )

    print_section("AUDIT RESULTS")

    for label, state, detail in checks:
        status(label, state, detail)

    print(GRAY + f"\n  Duration: {time.time() - started:.2f}s")
    print(GRAY + f"  Completed: {datetime.now():%Y-%m-%d %H:%M:%S}")

    line()
    pause()


# ==========================================
# 02 - INSTALLED APPLICATIONS
# ==========================================

def installed_applications():
    clear()
    show_header()

    print_section("INSTALLED APPLICATIONS")

    progress("Scanning installed applications")

    applications = get_installed_applications()

    if not applications:
        status(
            "Application inventory",
            "NOT FOUND",
            "No registered applications were found."
        )

    else:
        status(
            "Application inventory",
            "FOUND",
            f"{len(applications)} applications detected."
        )

        line()

        for index, app in enumerate(applications, start=1):

            print(
                WHITE + f"\n  [{index:03}] "
                + app["name"]
            )

            print(
                GRAY + f"        Version   : {app['version']}"
            )

            print(
                GRAY + f"        Publisher : {app['publisher']}"
            )

    line()

    print(
        GRAY + f"\n  Total applications: {len(applications)}"
    )

    pause()


# ==========================================
# 03 - SECURITY STATUS
# ==========================================

def security_status():
    clear()
    show_header()

    print_section("SECURITY STATUS")

    progress("Checking Windows security")

    checks = get_security_checks()

    print_section("SECURITY AUDIT RESULTS")

    for label, (state, detail) in checks:
        status(label, state, detail)

    line()

    found = sum(
        1 for _, (state, _) in checks
        if state == "FOUND"
    )

    warning = sum(
        1 for _, (state, _) in checks
        if state == "WARNING"
    )

    unknown = sum(
        1 for _, (state, _) in checks
        if state == "UNKNOWN"
    )

    print(GREEN + f"\n  Protected checks : {found}")
    print(YELLOW + f"  Warnings         : {warning}")
    print(RED + f"  Unknown          : {unknown}")

    pause()


# ==========================================
# 04 - DEEP FORENSIC DIAGNOSTICS
# ==========================================

def forensic_header(title):
    clear()
    show_header()

    print(RED + f"\n  DEEP FORENSIC / {title}")
    line()


def event_logs_audit():
    forensic_header("EVENT LOG ANALYSIS")

    progress("Reading Windows event logs")

    result = get_event_logs(hours=72, limit=50)

    if result["status"] != "success":
        status("Event Log", "UNKNOWN", result.get("message"))
    else:
        status(
            "Event Log",
            "FOUND",
            f"{result['total']} events collected."
        )

        for event in result["events"]:
            print()
            print_record("Time", event["time"])
            print_record("Event ID", event["event_id"])
            print_record("Source", event["source"])
            print_record("Level", event["level"])
            print_record("Message", event["message"][:200])

    pause()


def scheduled_tasks_audit():
    forensic_header("SCHEDULED TASKS")

    progress("Reading scheduled tasks")

    result = get_scheduled_tasks(limit=200)

    if result["status"] != "success":
        status("Scheduled Tasks", "UNKNOWN", result.get("message"))
    else:
        status(
            "Scheduled Tasks",
            "FOUND",
            f"{result['total']} tasks collected."
        )

        for task in result["tasks"]:
            print()
            print_record("Name", task["name"])
            print_record("Location", task["path"])
            print_record("State", task["state"])
            print_record("Action", task["actions"][:200])

    pause()


def services_audit():
    forensic_header("SERVICES ANALYSIS")

    progress("Reading Windows services")

    result = get_services(limit=500)

    if result["status"] != "success":
        status("Services", "UNKNOWN", result.get("message"))
    else:
        status(
            "Services",
            "FOUND",
            f"{result['total']} services collected."
        )

        for service in result["services"]:
            print()
            print_record("Name", service["display_name"])
            print_record("Service ID", service["name"])
            print_record("State", service["state"])
            print_record("Start mode", service["start_mode"])
            print_record("Account", service["account"])
            print_record("Path", service["path"][:200])

    pause()


def startup_audit():
    forensic_header("STARTUP AUDIT")

    progress("Reading startup entries")

    result = get_startup_items()

    status(
        "Startup entries",
        "FOUND" if result["total"] else "NOT FOUND",
        f"{result['total']} entries collected."
    )

    for item in result["items"]:
        print()
        print_record("Name", item["name"])
        print_record("Source", item["source"])
        print_record("Location", item["location"])
        print_record("Command", item["command"][:200])

    for warning in result.get("warnings", []):
        status("Access warning", "WARNING", warning)

    pause()


def integrity_audit():
    forensic_header("SYSTEM INTEGRITY")

    print(YELLOW + "\n  This check may take several minutes.")
    print(GRAY + "  It verifies Windows components without repairing them.")

    input(GRAY + "\n  Press ENTER to begin...")

    result = get_system_integrity()

    for name, data in result["results"].items():

        print()
        print(WHITE + f"  [{name.upper()}]")

        if data["success"]:
            status(
                name.upper(),
                "FOUND",
                "Diagnostic command completed."
            )
        else:
            status(
                name.upper(),
                "WARNING",
                data.get("error", "Check did not complete.")
            )

        output = data.get("output", "")

        if output:
            print(GRAY + "  " + output[-1500:].replace("\n", "\n  "))

        error = data.get("error", "")

        if error:
            print(YELLOW + "  " + error[:1000])

    pause()


def signature_audit():
    forensic_header("DIGITAL SIGNATURE AUDIT")

    print(WHITE + "\n  Enter the full path of the file to inspect.")
    print(GRAY + "  Example: C:\\Windows\\System32\\notepad.exe")

    file_path = input(RED + "\n  File path: ").strip().strip('"')

    if not file_path:
        status("File path", "WARNING", "No path entered.")
        pause()
        return

    progress("Checking digital signature")

    result = check_digital_signature(file_path)

    if result["status"] != "success":
        status(
            "Signature check",
            "UNKNOWN",
            result.get("message", "Check failed.")
        )

    else:
        signature = result["signature"]

        print_section("SIGNATURE RESULTS")

        print_record("File", result["file"])
        print_record("Status", signature.get("Status"))
        print_record("Message", signature.get("StatusMessage"))
        print_record("Signer", signature.get("Signer"))
        print_record("Issuer", signature.get("Issuer"))
        print_record("Thumbprint", signature.get("Thumbprint"))

        print(
            YELLOW
            + "\n  Signature status alone does not prove a file is safe or harmful."
        )

    pause()


def timeline_audit():
    forensic_header("TIMELINE ANALYSIS")

    print(WHITE + "\n  Enter one or more file/folder paths.")
    print(GRAY + "  Separate multiple paths with a semicolon (;).")

    raw_paths = input(RED + "\n  Paths: ").strip()

    if not raw_paths:
        status("Timeline", "WARNING", "No paths entered.")
        pause()
        return

    paths = [
        path.strip().strip('"')
        for path in raw_paths.split(";")
        if path.strip()
    ]

    result = get_file_timeline(paths)

    for item in result["timeline"]:
        print()
        print_record("Name", item["name"])
        print_record("Type", item["type"])
        print_record("Path", item["path"])
        print_record("Created", item["created"])
        print_record("Modified", item["modified"])
        print_record("Accessed", item["accessed"])
        print_record("Size", item["size_bytes"])

    for error in result["errors"]:
        status("Timeline warning", "WARNING", error["error"])

    print(GRAY + f"\n  Total records: {result['total']}")

    pause()


def correlation_audit():
    forensic_header("CROSS-EVENT CORRELATION")

    progress("Collecting audit information")

    tasks = get_scheduled_tasks(limit=200)
    services = get_services(limit=500)
    startup = get_startup_items()

    if (
        tasks["status"] != "success"
        or services["status"] != "success"
        or startup["status"] != "success"
    ):
        status(
            "Correlation",
            "UNKNOWN",
            "One or more source modules could not be read."
        )
        pause()
        return

    result = correlate_findings(
        scheduled_tasks=tasks["tasks"],
        services=services["services"],
        startup_items=startup["items"]
    )

    print_section("CORRELATION RESULTS")

    print_record("Matches", result["total_matches"])

    for finding in result["findings"]:
        print()
        print_record("Type", finding["type"])
        print_record("Task / Service", finding.get(
            "task",
            finding.get("service", "N/A")
        ))
        print_record("Startup entries", finding["startup_entries"])
        print_record("Matched path", finding["matched_path"])
        print_record("Review status", finding["risk"])

    print(GRAY + "\n  " + result["note"])

    pause()


def game_remnants_audit():
    forensic_header("GAME REMNANTS FORENSICS")

    progress("Searching known game-related folders")

    result = get_game_remnants()

    print_section("GAME REMNANTS RESULTS")

    print_record("Folders checked", result["checked_folders"])
    print_record("Potential findings", result["total_findings"])

    for item in result["findings"]:
        print()
        print_record("Name", item["name"])
        print_record("Path", item["path"])
        print_record("Modified", item["modified"])
        print_record("Classification", item["classification"])
        print_record("Status", item["status"])

    for error in result["errors"]:
        status("Access warning", "WARNING", error["error"])

    print(GRAY + "\n  " + result["note"])

    pause()


# ==========================================
# FORENSIC MENU
# ==========================================

def forensic_menu():

    options = {
        "01": event_logs_audit,
        "02": scheduled_tasks_audit,
        "03": services_audit,
        "04": startup_audit,
        "05": integrity_audit,
        "06": signature_audit,
        "07": timeline_audit,
        "08": correlation_audit,
        "09": game_remnants_audit
    }

    while True:
        clear()
        show_header()

        print(RED + "\n  DEEP FORENSIC DIAGNOSTICS")
        print(GRAY + "  Advanced read-only system audit")
        line()

        print(WHITE + "\n  [01] Event Log Analysis")
        print(WHITE + "  [02] Scheduled Tasks Audit")
        print(WHITE + "  [03] Services Analysis")
        print(WHITE + "  [04] Startup Audit")
        print(WHITE + "  [05] System Integrity")
        print(WHITE + "  [06] Digital Signature Audit")
        print(WHITE + "  [07] Timeline Analysis")
        print(WHITE + "  [08] Cross-Event Correlation")
        print(WHITE + "  [09] Game Remnants Forensics")

        print(RED + "\n  [00] Back to Main Menu")

        line()

        choice = input(RED + "\n  Select diagnostic: ").strip()

        if choice == "00":
            break

        function = options.get(choice)

        if function:
            run_safely(function)

        else:
            print(YELLOW + "\n  [WARNING] Invalid option.")
            time.sleep(1)



# ==========================================
# 05 - ADVANCED DIAGNOSTIC & REPORT
# ==========================================

def advanced_diagnostic_report():
    clear()
    show_header()
    print_section("ADVANCED DIAGNOSTIC & REPORT")

    print(GRAY + "  Running read-only system diagnostics...\n")
    report_data = run_advanced_diagnostics()

    if not report_data:
        status("Diagnostic report", "WARNING", "No report data was returned.")
        pause()
        return

    print(GREEN + "\n  [COMPLETE] Diagnostic collection finished.")
    print(GRAY + "  Generating JSON and PDF reports...\n")

    json_path = generate_json_report(report_data)
    pdf_path = generate_pdf_report(report_data)

    print_section("REPORTS GENERATED")
    if json_path:
        status("JSON report", "FOUND", str(json_path))
    else:
        status("JSON report", "UNKNOWN", "Generator did not return a file path.")

    if pdf_path:
        status("PDF report", "FOUND", str(pdf_path))
    else:
        status("PDF report", "UNKNOWN", "Generator did not return a file path.")

    print(GRAY + "\n  Reports are saved in the reports folder.")
    pause()


# ==========================================
# MAIN MENU
# ==========================================

def main_menu():

    while True:
        clear()
        show_header()

        now = datetime.now()

        print(WHITE + "\n  SYSTEM OVERVIEW")
        print(GRAY + f"  Device : {platform.node()}")
        print(GRAY + f"  Date   : {now:%Y-%m-%d}")
        print(GRAY + f"  Time   : {now:%H:%M:%S}")

        line()

        print(RED + "\n  MAIN MENU")

        print(WHITE + "\n  [01] Computer information")
        print(WHITE + "  [02] Installed applications")
        print(WHITE + "  [03] Security status")
        print(RED + "  [04] DEEP FORENSIC DIAGNOSTICS")
        print(RED + "  [05] ADVANCED DIAGNOSTIC & REPORT")

        print(RED + "\n  [00] Exit")

        line()

        choice = input(RED + "\n  Select option: ").strip()

        if choice == "01":
            run_safely(computer_information)

        elif choice == "02":
            run_safely(installed_applications)

        elif choice == "03":
            run_safely(security_status)

        elif choice == "04":
            run_safely(forensic_menu)

        elif choice == "05":
            run_safely(advanced_diagnostic_report)

        elif choice == "00":
            clear()
            centered("OKU-RUZEN SESSION CLOSED.", RED)
            centered("Thank you for using the system.", GRAY)
            print()
            break

        else:
            print(YELLOW + "\n  [WARNING] Invalid option.")
            time.sleep(1)


# ==========================================
# APPLICATION ENTRY POINT
# ==========================================

def main():

    try:
        intro()
        matrix_rain()
        main_menu()

    except KeyboardInterrupt:
        print(RED + "\n\n  SESSION INTERRUPTED.")

    except Exception as error:
        print(RED + f"\n  [SYSTEM ERROR] {error}")

    finally:
        print(Style.RESET_ALL)


if __name__ == "__main__":
    main()
