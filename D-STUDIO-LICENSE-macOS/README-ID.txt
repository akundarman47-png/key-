# D-STUDIO LICENSE — macOS

Paket ini berisi source aplikasi dan workflow untuk membangun aplikasi `.app`
di GitHub Actions. Build dibuat terpisah untuk Intel dan Apple Silicon karena
PyInstaller tidak melakukan cross-compile macOS secara langsung.

## Cara mendapatkan aplikasi `.app` tanpa memiliki Mac

1. Buat repository GitHub baru dan upload semua isi folder ini.
2. Buka tab **Actions** pada repository.
3. Pilih workflow **Build D-STUDIO LICENSE for macOS**.
4. Klik **Run workflow**.
5. Setelah selesai, buka hasil workflow dan unduh artifact:
   - `D-STUDIO-LICENSE-Intel-x86_64` untuk Mac Intel.
   - `D-STUDIO-LICENSE-Apple-Silicon-arm64` untuk Mac M1/M2/M3/M4 dan seterusnya.
6. Ekstrak ZIP di Mac, lalu buka `D-STUDIO LICENSE.app`.

Pada Mac yang menghalangi aplikasi dari pengembang tak dikenal, pengguna mungkin
perlu klik kanan aplikasi > Open, lalu konfirmasi Open. Untuk distribusi luas,
aplikasi sebaiknya ditandatangani dan dinotariskan dengan Apple Developer ID.

## Lokasi file lisensi

Aplikasi membuat file:

`~/Library/Application Support/DStudio/license.dat`

Aplikasi PHOTO SELECTION harus membaca file dari lokasi yang sama di macOS.

## PENTING — kecocokan dengan aplikasi utama

Fungsi dan SECRET_KEY di sini mengikuti kode `license_tool.py` yang diberikan.
Aplikasi PHOTO SELECTION harus memakai algoritma yang sama:
- `sha256(str(uuid.getnode()).encode()).hexdigest()` untuk machine ID.
- `sha256((machine_id + SECRET_KEY).encode()).hexdigest()` untuk isi lisensi.

## Catatan keamanan

Metode ini adalah mekanisme aktivasi sederhana, bukan perlindungan lisensi yang
kuat: program aktivator yang dibagikan ke pelanggan dapat membuat lisensi untuk
komputer yang menjalankannya. SECRET_KEY yang ditanam di aplikasi juga dapat
diekstrak oleh pihak yang ahli. Untuk lisensi komersial, sebaiknya gunakan
penerbitan lisensi di sisi pemilik dan tanda tangan digital (mis. Ed25519),
bukan membagikan generator lisensi otomatis.
