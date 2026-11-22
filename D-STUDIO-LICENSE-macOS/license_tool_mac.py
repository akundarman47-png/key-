import hashlib
import os
import platform
import uuid
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

APP_NAME = "D-STUDIO LICENSE"
SECRET_KEY = "DSTUDIO_PRIVATE_KEY_2026"

def get_license_dir() -> Path:
    """Lokasi lisensi yang sama harus dipakai oleh aplikasi PHOTO SELECTION."""
    system = platform.system()
    if system == "Darwin":
        return Path.home() / "Library" / "Application Support" / "DStudio"
    if system == "Windows":
        return Path(os.environ.get("PROGRAMDATA", r"C:\ProgramData")) / "DStudio"
    return Path.home() / ".local" / "share" / "DStudio"

def get_machine_id() -> str:
    # Harus identik dengan fungsi get_machine_id() di aplikasi utama.
    return hashlib.sha256(str(uuid.getnode()).encode("utf-8")).hexdigest()

def generate_license(machine_id: str) -> str:
    # Harus identik dengan fungsi generate_license() di aplikasi utama.
    return hashlib.sha256((machine_id + SECRET_KEY).encode("utf-8")).hexdigest()

def activate_license() -> Path:
    license_dir = get_license_dir()
    license_dir.mkdir(parents=True, exist_ok=True)
    license_file = license_dir / "license.dat"
    license_file.write_text(generate_license(get_machine_id()), encoding="utf-8")
    return license_file

def main():
    root = tk.Tk()
    root.withdraw()
    try:
        license_file = activate_license()
        messagebox.showinfo(
            APP_NAME,
            "Lisensi berhasil dibuat!\n\n"
            "D-STUDIO PHOTO SELECTION siap dicoba.\n\n"
            f"Lokasi file:\n{license_file}",
            parent=root,
        )
    except Exception as exc:
        messagebox.showerror(
            APP_NAME,
            f"Aktivasi gagal:\n{exc}",
            parent=root,
        )
    finally:
        root.destroy()

if __name__ == "__main__":
    main()
