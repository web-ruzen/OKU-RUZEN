
import os
from datetime import datetime


def get_file_timeline(file_paths):

    if not isinstance(file_paths, (list, tuple)):
        raise ValueError("file_paths list yoki tuple bo'lishi kerak.")

    timeline = []
    errors = []

    for file_path in file_paths:

        if not isinstance(file_path, str):
            continue

        file_path = os.path.abspath(file_path)

        try:
            if not os.path.exists(file_path):
                errors.append({
                    "path": file_path,
                    "error": "Fayl yoki papka topilmadi."
                })
                continue

            stats = os.stat(file_path)

            timeline.append({
                "name": os.path.basename(file_path),
                "path": file_path,
                "type": "directory" if os.path.isdir(file_path) else "file",
                "created": datetime.fromtimestamp(
                    stats.st_ctime
                ).isoformat(sep=" ", timespec="seconds"),
                "modified": datetime.fromtimestamp(
                    stats.st_mtime
                ).isoformat(sep=" ", timespec="seconds"),
                "accessed": datetime.fromtimestamp(
                    stats.st_atime
                ).isoformat(sep=" ", timespec="seconds"),
                "size_bytes": stats.st_size
            })

        except OSError as error:
            errors.append({
                "path": file_path,
                "error": str(error)
            })

    timeline.sort(
        key=lambda item: item["modified"],
        reverse=True
    )

    return {
        "status": "success",
        "total": len(timeline),
        "timeline": timeline,
        "errors": errors
    }
