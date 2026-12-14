
import os
import winreg
from datetime import datetime


REGISTRY_PATHS = [
    (winreg.HKEY_CURRENT_USER,
     r"Software\Microsoft\Windows\CurrentVersion\Run"),
    (winreg.HKEY_LOCAL_MACHINE,
     r"Software\Microsoft\Windows\CurrentVersion\Run"),
    (winreg.HKEY_LOCAL_MACHINE,
     r"Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Run"),
]


STARTUP_FOLDERS = [
    os.path.join(
        os.environ.get("APPDATA", ""),
        r"Microsoft\Windows\Start Menu\Programs\Startup"
    ),
    os.path.join(
        os.environ.get("PROGRAMDATA", ""),
        r"Microsoft\Windows\Start Menu\Programs\Startup"
    )
]


def get_startup_items():

    items = []
    errors = []

    # Registry yozuvlarini o'qish
    for root, path in REGISTRY_PATHS:
        try:
            with winreg.OpenKey(root, path) as key:
                count = winreg.QueryInfoKey(key)[1]

                for index in range(count):
                    try:
                        name, value, _ = winreg.EnumValue(key, index)

                        items.append({
                            "name": name,
                            "command": str(value),
                            "source": "Registry",
                            "location": path
                        })

                    except OSError:
                        continue

        except FileNotFoundError:
            continue

        except PermissionError:
            errors.append(f"Registry ruxsati yo'q: {path}")

        except OSError as error:
            errors.append(str(error))

    # Startup papkalarini o'qish
    for folder in STARTUP_FOLDERS:

        if not os.path.isdir(folder):
            continue

        try:
            for filename in os.listdir(folder):

                full_path = os.path.join(folder, filename)

                items.append({
                    "name": filename,
                    "command": full_path,
                    "source": "Startup Folder",
                    "location": folder
                })

        except PermissionError:
            errors.append(f"Papka ruxsati yo'q: {folder}")

        except OSError as error:
            errors.append(str(error))

    return {
        "status": "success",
        "checked_at": datetime.now().isoformat(timespec="seconds"),
        "total": len(items),
        "items": items,
        "warnings": errors
    }
