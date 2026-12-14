
import subprocess
import json
from datetime import datetime


def get_services(limit=500):

    if not isinstance(limit, int) or not 1 <= limit <= 2000:
        raise ValueError("limit 1 dan 2000 gacha bo'lishi kerak.")

    script = r"""
    [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)

    Get-CimInstance Win32_Service |
    Select-Object -First LIMIT_VALUE `
        Name, DisplayName, State, StartMode, StartName, PathName |
    ConvertTo-Json -Depth 3
    """

    script = script.replace("LIMIT_VALUE", str(limit))

    try:
        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                script
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=45,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
        )

        if result.returncode != 0:
            return {
                "status": "error",
                "message": result.stderr.strip(),
                "services": []
            }

        output = result.stdout.strip()

        if not output:
            return {
                "status": "success",
                "total": 0,
                "services": []
            }

        data = json.loads(output)

        if isinstance(data, dict):
            data = [data]

        services = []

        for item in data:
            services.append({
                "name": item.get("Name", ""),
                "display_name": item.get("DisplayName", ""),
                "state": item.get("State", "Unknown"),
                "start_mode": item.get("StartMode", "Unknown"),
                "account": item.get("StartName", ""),
                "path": item.get("PathName", "")
            })

        return {
            "status": "success",
            "checked_at": datetime.now().isoformat(timespec="seconds"),
            "total": len(services),
            "services": services
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "message": "Tekshiruv vaqti tugadi.",
            "services": []
        }

    except json.JSONDecodeError:
        return {
            "status": "error",
            "message": "JSON formatini o'qishda xatolik.",
            "services": []
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error),
            "services": []
        }
