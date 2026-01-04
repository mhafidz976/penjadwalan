# Sistem Penjadwalan Mata Kuliah AI - Panduan Instalasi

## Masalah Umum: pip tidak ditemukan

### Solusi 1: Jalankan install.bat
Saya telah membuat file `install.bat` yang otomatis mengatasi masalah instalasi:

```bash
install.bat
```

### Solusi 2: Instalasi Manual

#### Langkah 1: Pastikan Python terinstal
Buka Command Prompt dan jalankan:
```bash
python --version
```

Jika muncul error, instal Python dari: https://python.org
**Penting**: Centang "Add Python to PATH" saat instalasi

#### Langkah 2: Instal pip (jika belum ada)
```bash
python -m ensurepip --default-pip
```

#### Langkah 3: Instal dependensi
```bash
python -m pip install Flask==2.3.3
python -m pip install Werkzeug==2.3.7
```

### Solusi 3: Download Manual

1. Download Flask: https://pypi.org/project/Flask/
2. Download Werkzeug: https://pypi.org/project/Werkzeug/
3. Extract dan copy ke folder Python site-packages

### Solusi 4: Gunakan Python Launcher
```bash
py -m pip install Flask==2.3.3
py -m pip install Werkzeug==2.3.7
```

## Verifikasi Instalasi

Jalankan perintah ini untuk memastikan semua dependensi terinstal:
```bash
python -c "import flask, werkzeug; print('Semua dependensi siap!')"
```

## Menjalankan Aplikasi

Setelah instalasi berhasil, jalankan:
```bash
python web_app.py
```

Kemudian buka browser: http://localhost:5000

## Jika Masalah Berlanjut

1. **Restart Command Prompt** setelah instalasi Python
2. **Cek PATH environment** untuk Python
3. **Gunakan PowerShell** sebagai alternatif Command Prompt
4. **Instal ulang Python** dengan opsi "Add to PATH"

## Mode Alternatif (Tanpa Web)

Jika web application bermasalah, gunakan mode command line:
```bash
python main.py
```
