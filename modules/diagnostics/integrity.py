
import subprocess
from datetime import datetime


def run_diagnostic(command, timeout=120):
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            creationflags=getattr(
                subprocess, "CREATE_NO_WINDOW", 0
            )
        )

        return {
            "success": result.returncode == 0,
            "return_code": result.returncode,
            "output": result.stdout.strip(),
            "error": result.stderr.strip()
        }

    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "return_code": None,
            "output": "",
            "error": "Tekshiruv vaqti tugadi."
        }

    except Exception as error:
        return {
            "success": False,
            "return_code": None,
            "output": "",
            "error": str(error)
        }


def get_system_integrity():
    results = {}

    # Windows tizim fayllari: faqat tekshirish
    results["sfc"] = run_diagnostic(
        ["sfc", "/verifyonly"],
        timeout=300
    )

    # Windows image: faqat tekshirish
    results["dism"] = run_diagnostic(
        [
            "DISM.exe",
            "/Online",
            "/Cleanup-Image",
            "/CheckHealth"
        ],
        timeout=120
    )

    return {
        "status": "completed",
        "checked_at": datetime.now().isoformat(
            timespec="seconds"
        ),
        "results": results
    }
