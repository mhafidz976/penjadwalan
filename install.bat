@echo off
echo Sistem Penjadwalan Mata Kuliah AI - Instalasi Manual
echo =================================================

echo.
echo Masalah: pip tidak ditemukan
echo Solusi: Instalasi manual dependensi

echo.
echo Langkah 1: Cek instalasi Python
echo.

REM Coba berbagai cara untuk menjalankan Python
"C:\Users\pol\AppData\Local\Microsoft\WindowsApps\python.exe" --version >nul 2>&1
if errorlevel 1 (
    echo Python tidak ditemukan di jalur standar
    echo Silakan instal Python dari https://python.org
    echo Pastikan mencentang "Add Python to PATH" saat instalasi
    pause
    exit /b 1
)

echo Python ditemukan!

echo.
echo Langkah 2: Instal dependensi secara manual
echo.

REM Coba instal dengan python -m pip
"C:\Users\pol\AppData\Local\Microsoft\WindowsApps\python.exe" -m pip install Flask==2.3.3
if errorlevel 1 (
    echo.
    echo Metode 1 gagal. Mencoba metode alternatif...
    echo.
    
    REM Coba download dan instal pip manual
    echo Download pip...
    powershell -Command "Invoke-WebRequest -Uri 'https://bootstrap.pypa.io/get-pip.py' -OutFile 'get-pip.py'"
    
    echo Instal pip...
    "C:\Users\pol\AppData\Local\Microsoft\WindowsApps\python.exe" get-pip.py
    
    echo Instal dependensi...
    "C:\Users\pol\AppData\Local\Microsoft\WindowsApps\python.exe" -m pip install Flask==2.3.3 Werkzeug==2.3.7
)

echo.
echo Langkah 3: Verifikasi instalasi
"C:\Users\pol\AppData\Local\Microsoft\WindowsApps\python.exe" -c "import flask; print('Flask berhasil diinstal:', flask.__version__)"

echo.
echo Instalasi selesai!
echo.
echo Untuk menjalankan aplikasi:
echo python web_app.py
echo.
pause
