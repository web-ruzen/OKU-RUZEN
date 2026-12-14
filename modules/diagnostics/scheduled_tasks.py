
import subprocess
import json
from datetime import datetime


def get_scheduled_tasks(limit=200):

    if not isinstance(limit, int) or not 1 <= limit <= 1000:
        raise ValueError("limit 1 dan 1000 gacha bo'lishi kerak.")

    script = r"""
    [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)

    Get-ScheduledTask -ErrorAction SilentlyContinue |
    Select-Object -First LIMIT_VALUE @{
        Name='TaskName';
        Expression={$_.TaskName}
    }, @{
        Name='TaskPath';
        Expression={$_.TaskPath}
    }, @{
        Name='State';
        Expression={$_.State.ToString()}
    }, @{
        Name='Actions';
        Expression={
            ($_.Actions | ForEach-Object {
                "$($_.Execute) $($_.Arguments)".Trim()
            }) -join ' | '
        }
    } |
    ConvertTo-Json -Depth 4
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
                "tasks": []
            }

        output = result.stdout.strip()

        if not output:
            return {
                "status": "success",
                "total": 0,
                "tasks": []
            }

        data = json.loads(output)

        if isinstance(data, dict):
            data = [data]

        tasks = []

        for item in data:
            tasks.append({
                "name": item.get("TaskName", ""),
                "path": item.get("TaskPath", ""),
                "state": item.get("State", "Unknown"),
                "actions": item.get("Actions", "")
            })

        return {
            "status": "success",
            "checked_at": datetime.now().isoformat(timespec="seconds"),
            "total": len(tasks),
            "tasks": tasks
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "message": "Tekshiruv vaqti tugadi.",
            "tasks": []
        }

    except json.JSONDecodeError:
        return {
            "status": "error",
            "message": "JSON formatini o'qishda xatolik.",
            "tasks": []
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error),
            "tasks": []
        }
