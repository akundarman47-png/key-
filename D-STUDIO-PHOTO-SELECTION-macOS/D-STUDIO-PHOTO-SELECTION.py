
import os
import shutil
import uuid
import hashlib
import re
import customtkinter as ctk
from tkinter import filedialog, Menu, messagebox

# ================== LISENSI BARU ==================
from dstudio_licensing import (
    LicenseSystemError,
    check_license,
    get_device_id,
    get_platform_id,
    save_license,
)

# ================== UI CONFIG ==================
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

APP_TITLE = "D-STUDIO PHOTO SELECTION"
PLACEHOLDER_TEXT = "Tempel nomor foto di sini, pisahkan baris"

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("820x560")
        self.minsize(780, 540)
        self.resizable(True, True)

        self.source_folder = ""
        self.target_folder = ""

        self._build_ui()

    # ================== UI ==================
    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(self, text=APP_TITLE, font=("Arial", 20, "bold")).grid(
            row=0, column=0, pady=(12, 6)
        )

        container = ctk.CTkFrame(self)
        container.grid(row=1, column=0, sticky="nsew", padx=15, pady=8)
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(2, weight=1)

        # ===== PREFIX =====
        prefix_frame = ctk.CTkFrame(container)
        prefix_frame.grid(row=0, column=0, sticky="ew", pady=5)
        prefix_frame.grid_columnconfigure((0,1,2,3,4,5), weight=1)

        ctk.CTkLabel(prefix_frame, text="Prefix Kamera ( Isi sesuai Nama depan file kamu sendiri)").grid(
            row=0, column=0, columnspan=6, sticky="w", padx=10, pady=(6,2)
        )

        self.prefix_entries = []
        for i in range(6):
            e = ctk.CTkEntry(prefix_frame)
            e.grid(row=1, column=i, padx=5, pady=5, sticky="ew")
            self._add_context_menu(e)
            self.prefix_entries.append(e)

        # ===== FORMAT =====
        format_frame = ctk.CTkFrame(container)
        format_frame.grid(row=1, column=0, sticky="ew", pady=5)
        format_frame.grid_columnconfigure((0,1,2,3), weight=1)

        ctk.CTkLabel(format_frame, text="Format File (.jpg .png .raw)").grid(
            row=0, column=0, columnspan=4, sticky="w", padx=10, pady=(6,2)
        )

        self.format_entries = []
        for i in range(4):
            e = ctk.CTkEntry(format_frame)
            e.grid(row=1, column=i, padx=5, pady=5, sticky="ew")
            self._add_context_menu(e)
            self.format_entries.append(e)

        # ===== NOMOR FOTO =====
        number_frame = ctk.CTkFrame(container)
        number_frame.grid(row=2, column=0, sticky="nsew", pady=5)
        number_frame.grid_columnconfigure(0, weight=1)
        number_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(number_frame, text="Nomor Foto Pilihan").grid(
            row=0, column=0, sticky="w", padx=10, pady=(6,2)
        )

        self.textbox = ctk.CTkTextbox(number_frame)
        self.textbox.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        self.textbox.insert("1.0", PLACEHOLDER_TEXT)
        self.textbox.bind("<FocusIn>", self._clear_placeholder)
        self.textbox.bind("<FocusOut>", self._restore_placeholder)
        self._add_context_menu(self.textbox)

        # ===== FOLDER =====
        folder_frame = ctk.CTkFrame(container)
        folder_frame.grid(row=3, column=0, sticky="ew", pady=6)
        folder_frame.grid_columnconfigure((0,1), weight=1)

        ctk.CTkButton(folder_frame, text="Folder Sumber",
                      command=self.choose_source).grid(row=0, column=0, padx=10, pady=8, sticky="ew")
        ctk.CTkButton(folder_frame, text="Folder Tujuan",
                      command=self.choose_target).grid(row=0, column=1, padx=10, pady=8, sticky="ew")

        # ===== BUTTON =====
        btn_frame = ctk.CTkFrame(container, fg_color="transparent")
        btn_frame.grid(row=4, column=0, pady=(10,4))

        ctk.CTkButton(btn_frame, text="SCAN",
                      width=160,
                      command=self.scan_photos).pack(side="left", padx=10)

        ctk.CTkButton(btn_frame, text="SORTIR FOTO",
                      fg_color="#2ecc71",
                      command=self.sort_photos,
                      width=160).pack(side="left", padx=10)

        ctk.CTkButton(btn_frame, text="RESET INPUT",
                      command=self.reset_input,
                      width=160).pack(side="left", padx=10)

        # ===== PROGRESS BAR =====
        self.progress = ctk.CTkProgressBar(container)
        self.progress.grid(row=5, column=0, sticky="ew", padx=20, pady=(6,4))
        self.progress.set(0)

        # ===== FOOTER =====
        ctk.CTkLabel(
            self,
            text="HASIL AKAN DI SIMPAN DI FOLDER TUJUAN",
            font=("Arial", 12, "bold")
        ).grid(row=2, column=0, pady=(2,0))

        ctk.CTkLabel(
            self,
            text="By Darman_photography",
            font=("Arial", 10),
            text_color="gray"
        ).grid(row=3, column=0, pady=(0,6))

    # ================== CONTEXT MENU ==================
    def _add_context_menu(self, widget):
        menu = Menu(self, tearoff=0)

        def copy():
            try:
                self.clipboard_clear()
                self.clipboard_append(widget.get("sel.first","sel.last"))
            except:
                pass

        def paste():
            try:
                widget.insert("insert", self.clipboard_get())
            except:
                pass

        def cut():
            try:
                copy()
                widget.delete("sel.first","sel.last")
            except:
                pass

        def delete():
            try:
                widget.delete("sel.first","sel.last")
            except:
                pass

        menu.add_command(label="Cut", command=cut)
        menu.add_command(label="Copy", command=copy)
        menu.add_command(label="Paste", command=paste)
        menu.add_separator()
        menu.add_command(label="Delete", command=delete)

        widget.bind("<Button-3>", lambda e: menu.tk_popup(e.x_root, e.y_root))

    # ================== PLACEHOLDER ==================
    def _clear_placeholder(self, event):
        if self.textbox.get("1.0","end").strip() == PLACEHOLDER_TEXT:
            self.textbox.delete("1.0","end")

    def _restore_placeholder(self, event):
        if not self.textbox.get("1.0","end").strip():
            self.textbox.insert("1.0", PLACEHOLDER_TEXT)

    # ================== NOTIF ==================
    def _notif_gagal(self):
        messagebox.showwarning(
            APP_TITLE,
            "ADA DATA YANG BELUM DIISI\n\n"
            "Silakan periksa kembali input Anda\n"
            "sebelum menjalankan proses sortir.\n\n"
            "Jika masih mengalami kendala,\n"
            "hubungi developer:\n\n"
            "Darman\n"
            "HP / WA : 0813-4834-1047"
        )
    def show_report(self, title, message):
        top = ctk.CTkToplevel(self)
        top.title(title)
        top.geometry("600x500")
        top.resizable(False, False)

        top.grab_set()

        frame = ctk.CTkFrame(top)
        frame.pack(expand=True, fill="both", padx=10, pady=10)

        ctk.CTkLabel(frame, text=title, font=("Arial", 16, "bold")).pack(pady=(10,5))

        textbox = ctk.CTkTextbox(frame)
        textbox.pack(padx=10, pady=5, fill="both", expand=True)

        textbox.insert("1.0", message)
        textbox.configure(state="disabled")

        ctk.CTkButton(frame, text="Tutup", fg_color="#2ecc71", command=top.destroy).pack(pady=10)

    # ================== AMBIL NOMOR ==================
    def get_numbers(self):
        numbers_raw = []

        for line in self.textbox.get("1.0","end").splitlines():
            m = re.search(r"(\d+)\s*$", line.strip())
            if m:
                numbers_raw.append(m.group(1))

        duplicates = sorted(set(n for n in numbers_raw if numbers_raw.count(n) > 1))
        numbers_unique = list(dict.fromkeys(numbers_raw))

        return numbers_unique, duplicates

    # ================== FOLDER ==================
    def choose_source(self):
        self.source_folder = filedialog.askdirectory()

    def choose_target(self):
        # Buka dialog Folder Tujuan di lokasi Folder Sumber yang sudah dipilih.
        options = {}
        if self.source_folder and os.path.isdir(self.source_folder):
            options["initialdir"] = self.source_folder
        self.target_folder = filedialog.askdirectory(**options)

    # ================== SCAN ==================
    # ================== SCAN ==================
    def scan_photos(self):
        if not self.source_folder:
            self._notif_gagal()
            return

        prefixes = [e.get().strip() for e in self.prefix_entries if e.get().strip()]
        numbers, duplicates = self.get_numbers()

        formats = []
        for e in self.format_entries:
            v = e.get().strip().lower()
            if v:
                if not v.startswith("."):
                    v = "." + v
                formats.append(v)
        if not formats:
            formats = [".jpg"]

        if not prefixes or not numbers:
            self._notif_gagal()
            return

        missing = []
        found_count = 0

        for num in numbers:
            found = False

            for p in prefixes:
                for f in formats:
                    if os.path.exists(os.path.join(self.source_folder, f"{p}{num}{f}")):
                        found = True
                        found_count += 1

            if not found:
                missing.append(num)

        report = ""

        if duplicates:
            report += "⚠ NOMOR DUPLIKAT:\n"
            report += "\n".join(duplicates)
            report += "\n\n"

        if missing:
            report += "❌ FILE TIDAK DITEMUKAN:\n"
            report += "\n".join(missing)
            report += "\n\n"

        report += "=========================\n"
        report += f"✅ FILE DITEMUKAN : {found_count}\n"
        report += f"❌ FILE TIDAK DITEMUKAN : {len(missing)}"

        self.show_report("HASIL SCAN", report)


    # ================== SORT ==================
    # ================== SORT ==================
    def sort_photos(self):
        if not self.source_folder or not self.target_folder:
            self._notif_gagal()
            return

        prefixes = [e.get().strip() for e in self.prefix_entries if e.get().strip()]
        numbers, duplicates = self.get_numbers()

        formats = []
        for e in self.format_entries:
            v = e.get().strip().lower()
            if v:
                if not v.startswith("."):
                    v = "." + v
                formats.append(v)

        if not formats:
            formats = [".jpg"]

        if not prefixes or not numbers:
            self._notif_gagal()
            return

        output = os.path.join(self.target_folder, "FOTO_PILIHAN")
        os.makedirs(output, exist_ok=True)

        total = len(numbers) * len(prefixes) * len(formats)
        done = 0
        copied = 0
        missing = []

        for num in numbers:
            found = False

            for p in prefixes:
                for f in formats:
                    src = os.path.join(self.source_folder, f"{p}{num}{f}")
                    dst = os.path.join(output, f"{p}{num}{f}")

                    if os.path.exists(src):
                        found = True
                        if not os.path.exists(dst):
                            shutil.copy2(src, dst)
                            copied += 1

                    done += 1
                    self.progress.set(done / total)
                    self.update_idletasks()

            if not found:
                missing.append(num)

        self.progress.set(0)

        report = ""

        if duplicates:
            report += "⚠ NOMOR DUPLIKAT:\n"
            report += "\n".join(duplicates)
            report += "\n\n"

        if missing:
            report += "❌ FILE TIDAK DITEMUKAN:\n"
            report += "\n".join(missing)
            report += "\n\n"

        report += "=========================\n"
        report += f"✅ FILE TERSALIN : {copied}\n"
        report += f"❌ FILE TIDAK DITEMUKAN : {len(missing)}"

        self.show_report("HASIL SORTIR", report)


    # ================== RESET ==================
    def reset_input(self):
        for e in self.prefix_entries + self.format_entries:
            e.delete(0,"end")
        self.textbox.delete("1.0","end")
        self.textbox.insert("1.0", PLACEHOLDER_TEXT)
        self.source_folder = ""
        self.target_folder = ""
        self.progress.set(0)

# ================== AKTIVASI LISENSI BARU ==================
def show_activation_window():
    try:
        device_id = get_device_id()
        platform_id = get_platform_id()
    except LicenseSystemError as error:
        messagebox.showerror(APP_TITLE, str(error))
        return

    activation = ctk.CTk()
    activation.title("AKTIVASI D-STUDIO")
    activation.geometry("700x390")
    activation.resizable(False, False)

    ctk.CTkLabel(
        activation,
        text="D-STUDIO PHOTO SELECTION",
        font=("Arial", 20, "bold"),
    ).pack(pady=(22, 6))

    ctk.CTkLabel(
        activation,
        text="Aplikasi belum diaktivasi pada perangkat ini.",
        font=("Arial", 13),
    ).pack(pady=(0, 14))

    platform_name = "Windows" if platform_id == "windows" else "macOS"
    ctk.CTkLabel(
        activation,
        text=f"Sistem Operasi: {platform_name}",
        font=("Arial", 12, "bold"),
    ).pack(pady=(0, 5))

    ctk.CTkLabel(
        activation,
        text="DEVICE ID (Kirimkan ID ini kepada admin):",
        font=("Arial", 12),
    ).pack(pady=(5, 4))

    device_entry = ctk.CTkEntry(
        activation,
        width=520,
        height=38,
        justify="center",
        font=("Consolas", 12),
    )
    device_entry.pack(pady=(0, 7))
    device_entry.insert(0, device_id)
    device_entry.configure(state="readonly")

    def copy_device_id():
        activation.clipboard_clear()
        activation.clipboard_append(device_id)
        messagebox.showinfo(APP_TITLE, "DEVICE ID berhasil disalin.")

    ctk.CTkButton(
        activation,
        text="SALIN DEVICE ID",
        width=190,
        command=copy_device_id,
    ).pack(pady=(0, 15))

    ctk.CTkLabel(
        activation,
        text="Masukkan kode aktivasi yang diberikan admin:",
        font=("Arial", 12),
    ).pack(pady=(0, 5))

    # Kolom kode lisensi dan tombol Tempel
    license_row = ctk.CTkFrame(activation, fg_color="transparent")
    license_row.pack(pady=(0, 12))

    license_entry = ctk.CTkEntry(
        license_row,
        width=470,
        height=38,
        placeholder_text="Tempel kode aktivasi di sini",
    )
    license_entry.pack(side="left", padx=(0, 8))

    def paste_license_code():
        try:
            code_from_clipboard = activation.clipboard_get()
            license_entry.delete(0, "end")
            license_entry.insert(0, code_from_clipboard.strip())
            license_entry.focus_set()
        except Exception:
            messagebox.showwarning(APP_TITLE, "Clipboard kosong atau tidak berisi teks.")

    ctk.CTkButton(
        license_row,
        text="TEMPEL",
        width=95,
        height=38,
        command=paste_license_code,
    ).pack(side="left")

    # Menu klik kanan pada kolom kode lisensi (termasuk pintasan Ctrl+V)
    license_context_menu = Menu(activation, tearoff=0)
    license_context_menu.add_command(label="Tempel", command=paste_license_code)

    def show_license_context_menu(event):
        try:
            license_context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            license_context_menu.grab_release()

    license_entry.bind("<Button-3>", show_license_context_menu)
    license_entry.bind("<Control-Button-1>", show_license_context_menu)  # klik kanan alternatif macOS
    license_entry.bind("<Control-v>", lambda event: paste_license_code())
    license_entry.bind("<Command-v>", lambda event: paste_license_code())  # macOS

    def activate():
        code = license_entry.get().strip()
        if not code:
            messagebox.showwarning(APP_TITLE, "Silakan masukkan kode aktivasi.")
            return

        try:
            save_license(code)
        except Exception as error:
            messagebox.showerror(APP_TITLE, str(error))
            return

        messagebox.showinfo(
            APP_TITLE,
            "Aktivasi berhasil!\n\nKlik Ok untuk Menjalankan Aplikasi TEURIMENG GEUNASEH.",
        )
        activation.destroy()
        App().mainloop()

    ctk.CTkButton(
        activation,
        text="AKTIVASI",
        width=190,
        height=40,
        fg_color="#2ecc71",
        hover_color="#27ae60",
        command=activate,
    ).pack(pady=(0, 10))

    activation.mainloop()


# ================== START ==================
if __name__ == "__main__":
    if check_license():
        App().mainloop()
    else:
        show_activation_window()