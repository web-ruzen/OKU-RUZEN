
import subprocess


def run_powershell(command):
    try:
        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                command
            ],
            capture_output=True,
            text=True,
            timeout=15,
            creationflags=subprocess.CREATE_NO_WINDOW
        )

        if result.returncode != 0:
            return None

        return result.stdout.strip()

    except (OSError, subprocess.TimeoutExpired):
        return None


def check_defender():
    result = run_powershell(
        "Get-MpComputerStatus | "
        "Select-Object -ExpandProperty AntivirusEnabled"
    )

    if result == "True":
        return "FOUND", "Windows Defender is enabled"

    if result == "False":
        return "WARNING", "Windows Defender is disabled"

    return "UNKNOWN", "Status unavailable"


def check_firewall():
    result = run_powershell(
        "Get-NetFirewallProfile | "
        "Select-Object -ExpandProperty Enabled"
    )

    if result is None:
        return "UNKNOWN", "Status unavailable"

    states = result.splitlines()

    if states and all(state.strip() == "True" for state in states):
        return "FOUND", "All firewall profiles are enabled"

    if "False" in states:
        return "WARNING", "One or more profiles are disabled"

    return "UNKNOWN", "Could not determine status"


def check_update_service():
    result = run_powershell(
        "(Get-Service wuauserv).Status"
    )

    if result == "Running":
        return "FOUND", "Windows Update service is running"

    if result == "Stopped":
        return "WARNING", "Windows Update service is stopped"

    return "UNKNOWN", "Status unavailable"


def get_security_checks():
    return [
        ("Windows Defender", check_defender()),
        ("Windows Firewall", check_firewall()),
        ("Windows Update", check_update_service())
    ]
