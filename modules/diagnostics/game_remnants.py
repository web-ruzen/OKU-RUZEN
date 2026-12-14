
import os
from datetime import datetime


GAME_FOLDERS = [
    "Steam",
    "SteamLibrary",
    "Epic Games",
    "Riot Games",
    "Riot Client",
    "VALORANT",
    "Counter-Strike Global Offensive",
    "Counter-Strike 2",
    "Minecraft",
    "Roblox",
    "Ubisoft",
    "Ubisoft Game Launcher",
    "Battle.net",
    "Blizzard Entertainment",
    "EA Games",
    "Electronic Arts",
    "Rockstar Games",
    "GOG Galaxy",
    "XboxGames"
]


def get_game_remnants():

    roots = [
        os.environ.get("PROGRAMFILES", ""),
        os.environ.get("PROGRAMFILES(X86)", ""),
        os.environ.get("PROGRAMDATA", ""),
        os.path.join(
            os.environ.get("USERPROFILE", ""),
            "Games"
        ),
        os.path.join(
            os.environ.get("USERPROFILE", ""),
            "Saved Games"
        ),
        os.path.join(
            os.environ.get("LOCALAPPDATA", ""),
            "Programs"
        )
    ]

    findings = []
    checked_folders = 0
    errors = []

    for root in roots:

        if not root or not os.path.isdir(root):
            continue

        try:
            for folder_name in os.listdir(root):

                full_path = os.path.join(root, folder_name)

                if not os.path.isdir(full_path):
                    continue

                checked_folders += 1

                if folder_name.lower() not in {
                    name.lower() for name in GAME_FOLDERS
                }:
                    continue

                try:
                    stats = os.stat(full_path)

                    findings.append({
                        "name": folder_name,
                        "path": full_path,
                        "modified": datetime.fromtimestamp(
                            stats.st_mtime
                        ).isoformat(
                            sep=" ",
                            timespec="seconds"
                        ),
                        "size_bytes": None,
                        "classification": "POTENTIAL_GAME_REMAINS",
                        "status": "REVIEW_REQUIRED"
                    })

                except OSError as error:
                    errors.append({
                        "path": full_path,
                        "error": str(error)
                    })

        except PermissionError:
            errors.append({
                "path": root,
                "error": "Ruxsat berilmadi."
            })

        except OSError as error:
            errors.append({
                "path": root,
                "error": str(error)
            })

    return {
        "status": "success",
        "checked_at": datetime.now().isoformat(
            timespec="seconds"
        ),
        "checked_folders": checked_folders,
        "total_findings": len(findings),
        "findings": findings,
        "errors": errors,
        "note": (
            "Topilgan papkalar o'yin qoldig'i bo'lishi mumkin. "
            "Ularning mavjudligi o'yin o'chirilganini isbotlamaydi. "
            "Hech qanday fayl o'chirilmadi."
        )
    }
