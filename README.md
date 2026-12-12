# PyOS — Mini Operating System dari Python

**PyOS** adalah sistem operasi simulasi (mini OS & shell) yang ditulis 100% menggunakan **Python standar** tanpa library tambahan. Proyek ini dirancang agar bisa langsung di-upload ke **GitHub** dan diakses lewat **GitHub Pages** (langsung di browser), **GitHub Codespaces**, atau **clone lokal**.

## Fitur Utama
- **Virtual File System (VFS)**: Operasi file & direktori (`ls`, `cd`, `pwd`, `mkdir`, `touch`, `cat`, `write`, `rm`, `cp`, `mv`, `tree`, serta redirect `>` dan `>>`).
- **Aplikasi WhatsApp (`wa`)**:
  - `wa send <nomor/kontak> <pesan>` — Mengirim pesan lewat WhatsApp Web / Aplikasi (otomatis menormalisasi nomor `08...` menjadi `628...`).
  - `wa api <nomor/kontak> <pesan>` — Kirim otomatis di latar belakang via API Fonnte (khusus mode terminal lokal/Codespaces).
  - `wa kontak add <nama> <nomor>` — Simpan buku kontak WhatsApp di dalam VFS PyOS.
  - `wa log` — Lihat riwayat pesan yang pernah dikirim.
- **Aplikasi Lain**: `calc <ekspresi>`, `todo`, `py <kode>`, `neofetch`, `ps`, `uptime`.

---

## Cara Mengakses Lewat GitHub

### 1. Upload ke Repository GitHub
1. Buat repository baru di GitHub (misalnya `pyos`).
2. Ekstrak folder ini dan upload semua file (`pyos.py`, `index.html`, `README.md`, `.devcontainer/devcontainer.json`) ke branch `main`.

### 2. Akses Langsung di Browser via GitHub Pages
1. Buka repository di GitHub -> **Settings** -> **Pages**.
2. Pada **Build and deployment**, pilih **Source: Deploy from a branch**, branch `main`, folder `/ (root)`, lalu **Save**.
3. Buka `https://<username-github-anda>.github.io/pyos/` dan jalankan `wa send 081234567890 Halo dari PyOS!`.

### 3. Akses Lewat GitHub Codespaces atau Lokal
```bash
python3 pyos.py
```
