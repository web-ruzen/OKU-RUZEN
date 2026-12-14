
import subprocess
import json
import os
from datetime import datetime


def check_digital_signature(file_path):

    if not isinstance(file_path, str) or not file_path.strip():
        return {
            "status": "error",
            "message": "Fayl manzili kiritilmagan."
        }

    file_path = os.path.abspath(file_path)

    if not os.path.isfile(file_path):
        return {
            "status": "error",
            "message": "Fayl topilmadi."
        }

    script = r"""
    $result = Get-AuthenticodeSignature -LiteralPath $args[0]

    [PSCustomObject]@{
        Status = $result.Status.ToString()
        StatusMessage = $result.StatusMessage
        Signer = if ($result.SignerCertificate) {
            $result.SignerCertificate.Subject
        } else { $null }
        Issuer = if ($result.SignerCertificate) {
            $result.SignerCertificate.Issuer
        } else { $null }
        Thumbprint = if ($result.SignerCertificate) {
            $result.SignerCertificate.Thumbprint
        } else { $null }
    } | ConvertTo-Json -Depth 3 -Compress
    """

    try:
        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                script,
                file_path
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
            creationflags=getattr(
                subprocess, "CREATE_NO_WINDOW", 0
            )
        )

        if result.returncode != 0:
            return {
                "status": "error",
                "message": result.stderr.strip()
            }

        data = json.loads(result.stdout)

        return {
            "status": "success",
            "checked_at": datetime.now().isoformat(
                timespec="seconds"
            ),
            "file": file_path,
            "signature": data
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "message": "Tekshiruv vaqti tugadi."
        }

    except json.JSONDecodeError:
        return {
            "status": "error",
            "message": "PowerShell javobini o'qib bo'lmadi."
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }
