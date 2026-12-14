
import subprocess
import json
from datetime import datetime


def get_event_logs(hours=72, limit=100):

    if not isinstance(hours, int) or not 1 <= hours <= 720:
        raise ValueError("hours 1 dan 720 gacha bo'lishi kerak.")

    if not isinstance(limit, int) or not 1 <= limit <= 500:
        raise ValueError("limit 1 dan 500 gacha bo'lishi kerak.")

    script = r"""
    [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)

    $start = (Get-Date).AddHours(-HOURS_VALUE)

    Get-WinEvent -FilterHashtable @{
        LogName = 'System'
        StartTime = $start
    } -MaxEvents LIMIT_VALUE -ErrorAction SilentlyContinue |
    Select-Object @{
        Name='TimeCreated';
        Expression={$_.TimeCreated.ToString('yyyy-MM-dd HH:mm:ss')}
    }, Id, ProviderName, LevelDisplayName, Message |
    ConvertTo-Json -Depth 3
    """

    script = script.replace("HOURS_VALUE", str(hours))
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
            timeout=30,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
        )

        if result.returncode != 0:
            return {
                "status": "error",
                "message": result.stderr.strip(),
                "events": []
            }

        output = result.stdout.strip()

        if not output:
            return {
                "status": "success",
                "total": 0,
                "events": []
            }

        data = json.loads(output)

        if isinstance(data, dict):
            data = [data]

        events = []

        for item in data:
            events.append({
                "time": str(item.get("TimeCreated", "")),
                "event_id": item.get("Id"),
                "source": item.get("ProviderName", "Unknown"),
                "level": item.get("LevelDisplayName", "Unknown"),
                "message": (item.get("Message") or "").strip()
            })

        return {
            "status": "success",
            "checked_at": datetime.now().isoformat(timespec="seconds"),
            "total": len(events),
            "events": events
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "message": "Tekshiruv vaqti tugadi.",
            "events": []
        }

    except json.JSONDecodeError:
        return {
            "status": "error",
            "message": "JSON formatini o'qishda xatolik.",
            "events": []
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error),
            "events": []
        }
