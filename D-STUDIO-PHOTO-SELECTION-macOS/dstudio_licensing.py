"""
D-STUDIO PHOTO SELECTION - Offline License Core
Shared Windows/macOS license format.

IMPORTANT:
- This file contains ONLY the public verification key.
- Never place the private signing key in the customer application.
- The private key belongs only in the administrator's License Generator.
"""

import base64
import hashlib
import json
import os
import platform
import re
import subprocess
import uuid
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


PRODUCT_ID = "D-STUDIO-PHOTO-SELECTION"
LICENSE_SCHEMA_VERSION = 1
PUBLIC_KEY_B64 = "PpbG1CDJzBnPKXw7LsDUU95IiSTLOun3Im9BINiGWG4="


class LicenseSystemError(Exception):
    """Raised when a stable device identity cannot be obtained."""


def get_platform_id():
    system = platform.system()
    if system == "Windows":
        return "windows"
    if system == "Darwin":
        return "macos"
    raise LicenseSystemError("Sistem operasi ini belum didukung.")


def get_data_directory():
    """Return the per-machine/per-user application support directory."""
    system = platform.system()

    if system == "Windows":
        base = os.environ.get("PROGRAMDATA")
        if not base:
            base = r"C:\ProgramData"
        directory = Path(base) / "DStudio"
    elif system == "Darwin":
        directory = Path.home() / "Library" / "Application Support" / "DStudio"
    else:
        raise LicenseSystemError("Sistem operasi ini belum didukung.")

    directory.mkdir(parents=True, exist_ok=True)
    return directory


def get_hardware_uuid():
    """Read the selected hardware identifier: SMBIOS UUID on Windows, IOPlatformUUID on Mac."""
    system = platform.system()

    try:
        if system == "Windows":
            command = [
                "powershell",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                "(Get-CimInstance -ClassName Win32_ComputerSystemProduct).UUID",
            ]
            kwargs = {
                "capture_output": True,
                "text": True,
                "check": True,
                "timeout": 15,
            }
            if hasattr(subprocess, "CREATE_NO_WINDOW"):
                kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW
            result = subprocess.run(command, **kwargs)
            value = result.stdout.strip().splitlines()[-1].strip() if result.stdout.strip() else ""
        elif system == "Darwin":
            result = subprocess.run(
                ["ioreg", "-rd1", "-c", "IOPlatformExpertDevice"],
                capture_output=True,
                text=True,
                check=True,
                timeout=15,
            )
            match = re.search(r'"IOPlatformUUID"\s*=\s*"([^"]+)"', result.stdout)
            value = match.group(1).strip() if match else ""
        else:
            raise LicenseSystemError("Sistem operasi ini belum didukung.")
    except LicenseSystemError:
        raise
    except Exception as exc:
        raise LicenseSystemError(
            "Identitas perangkat tidak dapat dibaca. Pastikan sistem operasi mendukung "
            "pembacaan UUID perangkat."
        ) from exc

    normalized = value.strip().strip("{}").lower()
    invalid_values = {
        "",
        "00000000-0000-0000-0000-000000000000",
        "ffffffff-ffff-ffff-ffff-ffffffffffff",
        "to be filled by o.e.m.",
        "default string",
    }
    if normalized in invalid_values or len(normalized) < 16:
        raise LicenseSystemError(
            "UUID perangkat kosong atau tidak valid. Aktivasi tidak dapat dilanjutkan "
            "pada perangkat ini."
        )

    return normalized


def get_installation_id():
    """
    Create once and retain the installation ID in the OS application-support folder.
    If that OS data folder is erased during an OS reinstall, a new ID is generated.
    """
    path = get_data_directory() / "installation.id"

    try:
        if path.exists():
            value = path.read_text(encoding="utf-8").strip()
            parsed = uuid.UUID(value)
            return str(parsed)

        value = str(uuid.uuid4())
        # Exclusive creation avoids replacing an ID if two app launches race.
        try:
            with path.open("x", encoding="utf-8") as handle:
                handle.write(value)
        except FileExistsError:
            value = path.read_text(encoding="utf-8").strip()
            value = str(uuid.UUID(value))

        try:
            os.chmod(path, 0o600)
        except OSError:
            pass

        return value
    except LicenseSystemError:
        raise
    except Exception as exc:
        raise LicenseSystemError(
            "Installation ID tidak dapat dibuat atau dibaca."
        ) from exc


def get_device_id():
    """Return the customer-facing ID bound to OS platform + hardware + installation."""
    platform_id = get_platform_id()
    hardware_uuid = get_hardware_uuid()
    installation_id = get_installation_id()

    identity = "|".join(
        (
            PRODUCT_ID,
            platform_id,
            hardware_uuid,
            installation_id,
        )
    )
    return hashlib.sha256(identity.encode("utf-8")).hexdigest().upper()


def _b64url_encode(raw):
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def _b64url_decode(value):
    if not isinstance(value, str) or not value:
        raise ValueError("Bagian kode lisensi kosong.")
    padding = "=" * ((4 - len(value) % 4) % 4)
    return base64.urlsafe_b64decode(value + padding)


def verify_license_code(license_code, expected_device_id=None):
    """
    Verify the Ed25519 signature and bind the license to this app, OS and device ID.
    Returns (True, message) on success, otherwise (False, reason).
    """
    try:
        parts = license_code.strip().split(".")
        if len(parts) != 2:
            return False, "Format kode aktivasi tidak benar."

        payload_bytes = _b64url_decode(parts[0])
        signature = _b64url_decode(parts[1])
        payload = json.loads(payload_bytes.decode("utf-8"))

        public_key = Ed25519PublicKey.from_public_bytes(
            base64.b64decode(PUBLIC_KEY_B64)
        )
        public_key.verify(signature, payload_bytes)

        if payload.get("v") != LICENSE_SCHEMA_VERSION:
            return False, "Versi lisensi tidak didukung."
        if payload.get("product") != PRODUCT_ID:
            return False, "Kode aktivasi bukan untuk D-STUDIO PHOTO SELECTION."
        if payload.get("platform") != get_platform_id():
            return False, "Kode aktivasi dibuat untuk sistem operasi yang berbeda."

        actual_device_id = expected_device_id or get_device_id()
        if payload.get("device_id") != actual_device_id:
            return False, "Kode aktivasi tidak cocok dengan perangkat ini."

        return True, "Lisensi valid."
    except InvalidSignature:
        return False, "Tanda tangan kode aktivasi tidak valid."
    except Exception as exc:
        return False, "Kode aktivasi tidak valid atau rusak."


def check_license():
    """Check the saved offline license file on this device."""
    try:
        license_path = get_data_directory() / "license.dat"
        if not license_path.is_file():
            return False
        license_code = license_path.read_text(encoding="utf-8").strip()
        valid, _reason = verify_license_code(license_code)
        return valid
    except Exception:
        return False


def save_license(license_code):
    """Verify first, then persist the signed license token."""
    valid, reason = verify_license_code(license_code)
    if not valid:
        raise ValueError(reason)

    license_path = get_data_directory() / "license.dat"
    temporary_path = license_path.with_suffix(".tmp")
    temporary_path.write_text(license_code.strip(), encoding="utf-8")
    try:
        os.chmod(temporary_path, 0o600)
    except OSError:
        pass
    temporary_path.replace(license_path)
