# Sistem Penjadwalan Mata Kuliah AI

Sistem penjadwalan cerdas berbasis kendala yang menghasilkan jadwal mata kuliah optimal sambil memenuhi kendala keras dan mengoptimalkan kendala lunak.

## Fitur

### 🤖 Penjadwalan Berbasis AI
- **Constraint Satisfaction Problem (CSP) Solver** menggunakan backtracking dengan heuristik
- **Pembuatan Solusi Ganda** untuk menemukan jadwal optimal
- **Optimasi Kualitas** berdasarkan kendala lunak

### 🔒 Kendala Keras (Wajib)
- **Tidak Ada Konflik Waktu**: Mencegah mata kuliah tumpang tindih di laboratorium yang sama
- **Satu Mata Kuliah per Laboratorium**: Memastikan satu mata kuliah per lab per slot waktu
- **Ketersediaan Dosen**: Memvalidasi ketersediaan dosen dan mencegah konflik
- **Jam Operasional**: Menegakkan jam operasional laboratorium
- **Durasi Mata Kuliah**: Sesuaikan dengan persyaratan kredit mata kuliah
- **Penugasan Lengkap**: Menjadwalkan semua 10 mata kuliah tanpa pengecualian

### 📊 Kendala Lunak (Optimasi)
- **Preferensi Waktu Dosen**: Mempertimbangkan waktu mengajar yang disukai dosen
- **Penggunaan Laboratorium Seimbang**: Mendistribusikan jadwal secara merata di seluruh lab
- **Hindari Slot Waktu Malam**: Meminimalkan sesi sore/malam
- **Prioritas Mata Kuliah Praktikum**: Menjadwalkan mata kuliah praktikum secara tepat
- **Kekompakan Jadwal**: Meminimalkan waktu idle antar sesi

### 🌐 Antarmuka Web
- **Desain Responsif Modern** dengan Bootstrap 5
- **Grid Jadwal Interaktif** visualisasi
- **Analisis Kualitas Real-time** dengan indikator progres
- **Dashboard Validasi Kendala**
- **Modal Ringkasan Data** dengan informasi detail
- **Fungsi Ekspor** untuk data jadwal

## Arsitektur Sistem

```
├── models.py              # Model data (Course, Laboratory, Lecturer, dll.)
├── constraints.py         # Validasi kendala keras
├── soft_constraints.py    # Optimasi kendala lunak
├── csp_solver.py         # Solver masalah kepuasan kendala
├── schedule_generator.py # Generator dan pengoptimal jadwal utama
├── web_app.py            # Aplikasi web Flask
├── main.py               # Antarmuka baris perintah
├── requirements.txt      # Dependensi Python
├── templates/
│   └── index.html       # Template antarmuka web
└── static/
    └── app.js          # JavaScript frontend
```

## Mulai Cepat

### 1. Instal Dependensi

**Jika pip tidak ditemukan:**
```bash
install.bat
```

**Atau instal manual:**
```bash
python -m pip install Flask==2.3.3
python -m pip install Werkzeug==2.3.7
```

*Lihat `INSTALL_GUIDE.md` untuk troubleshooting lengkap*

### 2. Jalankan Aplikasi Web
```bash
python web_app.py
```

Buka browser dan navigasi ke `http://localhost:5000`

### 3. Jalankan Versi Baris Perintah
```bash
# Hasilkan jadwal dengan pengaturan default
python main.py

# Mode interaktif
python main.py --interactive
```

## Panduan Penggunaan

### Antarmuka Web
1. **Inisialisasi Sistem**: Klik "Inisialisasi Data Sistem" untuk memuat data default mata kuliah, laboratorium, dosen, dan slot waktu
2. **Hasilkan Jadwal**: Atur jumlah solusi maksimum dan klik "Hasilkan Jadwal"
3. **Lihat Hasil**: Grid jadwal menampilkan jadwal optimal
4. **Analisis Kualitas**: Klik "Analisis Kualitas" untuk analisis kendala lunak detail
5. **Validasi Kendala**: Klik "Validasi Kendala" untuk memeriksa kepatuhan kendala keras
6. **Ekspor Jadwal**: Unduh jadwal sebagai JSON untuk penggunaan lebih lanjut

### Antarmuka Baris Perintah
Sistem menyediakan dua mode operasi:

#### Mode Otomatis
```bash
python main.py
```
- Secara otomatis memuat data default
- Menghasilkan jadwal optimal
- Menampilkan hasil dan mengekspor ke JSON

#### Mode Interaktif
```bash
python main.py --interactive
```
- Antarmuka berbasis menu
- Menghasilkan beberapa jadwal
- Memvalidasi jadwal yang ada
- Melihat statistik kualitas
- Mengekspor jadwal

## Detail Algoritma

### Implementasi CSP Solver
Sistem menggunakan **algoritma backtracking dengan heuristik**:

1. **Minimum Remaining Values (MRV)**: Memilih mata kuliah dengan opsi penjadwalan valid paling sedikit
2. **Least Constraining Value (LCV)**: Mengurutkan nilai domain untuk meminimalkan kendala pada variabel lain
3. **Forward Checking**: Memangkas nilai tidak konsisten sejak dini untuk mendeteksi kegagalan
4. **Random Restarts**: Beberapa percobaan dengan pengurutan domain yang diacak untuk solusi yang lebih baik

### Sistem Skor Kualitas
Setiap jadwal dievaluasi menggunakan sistem pembobotan:

```python
weights = {
    'lecturer_preference': 0.25,    # Waktu yang disukai dosen
    'balanced_usage': 0.20,        # Utilisasi lab yang merata
    'avoid_late': 0.20,           # Minimalkan slot malam
    'practical_priority': 0.20,    # Optimasi mata kuliah praktikum
    'compactness': 0.15           # Minimalkan waktu idle
}
```

## Data Sampel

Sistem menyertakan dataset sampel lengkap dengan:

- **10 Mata Kuliah**: Termasuk pemrograman, algoritma, basis data, fisika, kimia, dan matematika
- **5 Laboratorium**: Lab komputer, lab fisika, lab kimia, dan lab tujuan umum
- **5 Dosen**: Dari Ilmu Komputer, Fisika, Kimia, dan Matematika
- **25 Slot Waktu**: Senin-Jumat, 08:00 - 19:00 dalam blok 2 jam

## API Endpoints

### API Aplikasi Web
- `POST /api/setup_data` - Inisialisasi data sistem
- `POST /api/generate_schedule` - Hasilkan jadwal baru
- `POST /api/validate_schedule` - Validasi kendala keras
- `POST /api/analyze_quality` - Analisis kendala lunak
- `POST /api/export_schedule` - Ekspor jadwal ke JSON
- `GET /api/get_data_overview` - Dapatkan ringkasan data sistem

## Struktur File

### File yang Dihasilkan
- `optimal_schedule.json` - Jadwal terbaik dari pembuatan otomatis
- `schedule_option_1.json`, `schedule_option_2.json`, dll. - Jadwal alternatif
- `schedule_YYYYMMDD_HHMMSS.json` - Ekspor bertimestamp dari antarmuka web

## Spesifikasi Teknis

### Performa
- **Algoritma Backtracking**: Propagasi kendala yang efisien
- **Optimasi Heuristik**: MRV dan LCV untuk konvergensi lebih cepat
- **Solusi Ganda**: Menghasilkan dan membandingkan beberapa jadwal valid
- **Metrik Kualitas**: Penilaian dan optimasi real-time

### Skalabilitas
- **Desain Modular**: Mudah menambah kendala dan mata kuliah baru
- **Parameter Konfigurasi**: Bobot dan batas yang dapat disesuaikan
- **Model yang Dapat Diperluas**: Mudah menambah sumber daya dan atribut baru

## Berkontribusi

Untuk memperluas sistem:

1. **Tambah Kendala Baru**: Implementasikan di `constraints.py` (keras) atau `soft_constraints.py` (lunak)
2. **Modifikasi Model Data**: Perbarui `models.py` untuk entitas baru
3. **Tingkatkan Solver**: Perbaiki algoritma di `csp_solver.py`
4. **Perluas Antarmuka Web**: Tambah fitur ke `templates/index.html` dan `static/app.js`

## Lisensi

Proyek ini disediakan apa adanya untuk tujuan pendidikan dan penelitian.

## Dukungan

Untuk masalah atau pertanyaan:
1. Periksa definisi kendala dalam kasus penggunaan spesifik Anda
2. Verifikasi kompatibilitas data dengan persyaratan penjadwalan Anda
3. Sesuaikan bobot kendala untuk prioritas optimasi yang berbeda
