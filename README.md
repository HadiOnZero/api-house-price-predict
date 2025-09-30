# Sistem Absensi Face Recognition dengan Python 3

Aplikasi lengkap untuk sistem absensi berbasis face recognition yang terintegrasi dengan manajemen produk bengkel. Sistem ini menyediakan multiple interface: desktop GUI, web interface, dan REST API dengan tampilan modern menggunakan Tailwind CSS.

## Fitur Utama

### 🔍 Face Recognition
- Registrasi wajah karyawan baru
- Pengenalan wajah untuk absensi
- Multiple face encoding untuk akurasi tinggi
- Deteksi wajah real-time

### 📊 Sistem Absensi
- Check-in dan check-out otomatis
- Pencatatan waktu hadir
- Deteksi keterlambatan
- Rekap absensi harian, mingguan, bulanan

### 👥 Manajemen Karyawan
- Database karyawan lengkap
- Informasi departemen dan posisi
- Status aktif/non-aktif
- Integrasi dengan face encoding

### 🌐 Multi Interface
- **Desktop GUI**: Aplikasi desktop dengan Tkinter
- **Web Interface**: Aplikasi web modern dengan Flask + Tailwind CSS
- **REST API**: API lengkap untuk integrasi

### 🎨 Modern UI/UX
- **Tailwind CSS**: Tampilan modern dan responsive
- **Font Awesome**: Ikon yang konsisten dan profesional
- **Chart.js**: Visualisasi data yang interaktif
- **Responsive Design**: Works on desktop, tablet, and mobile

### 📦 Manajemen Produk Bengkel
- Manajemen sparepart dan oli
- Kategori produk
- Stok dan harga
- Pencarian dan filtering

## Instalasi

### Persyaratan Sistem
- Python 3.7 atau lebih baru
- Kamera/webcam
- 4GB RAM atau lebih (untuk face recognition)
- Storage 2GB untuk dependencies

### Langkah Instalasi Cepat (Recommended)

1. **Clone atau download project**
```bash
git clone <repository-url>
cd face-recognition-attendance
```

2. **Jalankan script setup otomatis**
```bash
# Windows
python setup.py

# Linux/Mac
python3 setup.py
```

Script setup akan:
- ✅ Cek versi Python
- ✅ Install semua dependencies
- ✅ Buat struktur direktori
- ✅ Inisialisasi database
- ✅ Buat data sample
- ✅ Buat file konfigurasi
- ✅ Buat script startup

### Langkah Instalasi Manual (Alternative)

Jika Anda ingin instalasi manual atau script setup gagal:

1. **Buat virtual environment**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Install additional dependencies for face recognition**
```bash
# Untuk Windows
pip install dlib==19.24.2

# Untuk Linux/Mac
pip install dlib
```

4. **Setup database dan konfigurasi**
```bash
# Buat database
python -c "import sqlite3; sqlite3.connect('bengkel.db').close(); sqlite3.connect('attendance.db').close()"

# Buat file konfigurasi
cp .env.example .env
```

## Cara Penggunaan

### Opsi 1: Menggunakan Script Startup (Recommended)

#### Windows
```bash
# Jalankan sistem lengkap
start.bat

# Stop sistem
stop.bat
```

#### Linux/Mac
```bash
# Jalankan sistem lengkap
./start.sh

# Stop sistem
./stop.sh
```

### Opsi 2: Manual Startup

#### 1. Jalankan Server API
```bash
python main.py
```
Server akan berjalan di `http://localhost:3000`

#### 2. Jalankan Aplikasi Web (Opsional)
```bash
python attendance_web.py
```
Akses web interface di `http://localhost:5000`

#### 3. Jalankan Aplikasi Desktop (Opsional)
```bash
# Pilihan 1: Enhanced version dengan database
python face-recognition.py

# Pilihan 2: Original GUI version
python absen.py
```

## Struktur File

```
face-recognition-attendance/
│
├── main.py                    # Flask API server
├── attendance_web.py          # Web interface
├── face-recognition.py        # Enhanced face recognition system
├── absen.py                   # Original GUI application
├── requirements.txt           # Python dependencies
├── bengkel.db                 # SQLite database
├── face_data.pkl              # Face encodings data
├── attendance.csv             # Attendance records (legacy)
├── attendance.db              # Attendance database (new)
│
├── templates/                 # HTML templates for web interface
│   ├── base.html
│   ├── dashboard.html
│   ├── face_recognition.html
│   ├── employees.html
│   ├── attendance.html
│   └── reports.html
│
└── static/                    # Static files (CSS, JS, images)
```

## API Endpoints

### Produk Bengkel
- `GET /api/products` - Get all products
- `POST /api/products` - Create new product
- `GET /api/products/{id}` - Get product by ID
- `PUT /api/products/{id}` - Update product
- `DELETE /api/products/{id}` - Delete product
- `GET /api/products/category/{category}` - Get by category
- `GET /api/products/search?q={query}` - Search products
- `GET /api/products/low-stock?threshold={number}` - Low stock products

### Manajemen Karyawan
- `GET /api/employees` - Get all employees
- `POST /api/employees` - Create new employee
- `GET /api/employees/{employee_id}` - Get employee by ID
- `PUT /api/employees/{employee_id}` - Update employee

### Sistem Absensi
- `GET /api/attendance` - Get attendance records
- `POST /api/attendance` - Mark attendance
- `GET /api/attendance/today` - Get today's attendance
- `GET /api/attendance/report` - Get attendance report

## Penggunaan Face Recognition System

### 1. Registrasi Karyawan Baru
```python
from face_recognition import FaceRecognitionAttendanceSystem

system = FaceRecognitionAttendanceSystem()
system.register_employee("EMP001", "John Doe", "IT", "Developer")
system.capture_face_encoding("EMP001")
```

### 2. Proses Absensi
```python
result = system.recognize_and_mark_attendance()
print(f"Attendance processed: {result['attendance_count']} records")
```

### 3. Laporan Absensi
```python
# Get attendance report
report = system.get_attendance_report("2024-01-01", "2024-01-31")

# Export to CSV
system.export_attendance_to_csv("january_report.csv")
```

## Troubleshooting

### Masalah Kamera
- Pastikan kamera terhubung dan tidak digunakan aplikasi lain
- Berikan izin kamera kepada aplikasi
- Cek di Device Manager (Windows) atau System Preferences (Mac)

### Error Face Recognition
- Pastikan `dlib` terinstall dengan benar
- Untuk Windows, gunakan versi yang sesuai dengan Python Anda
- Cek RAM - face recognition membutuhkan memory yang cukup

### Database Error
- Hapus file `*.db` jika terjadi error database
- Pastikan SQLite terinstall
- Cek permission file/directory

## Keamanan

- Face encoding disimpan dalam format terenkripsi
- API menggunakan CORS untuk keamanan cross-origin
- Database menggunakan SQLite dengan file-based security
- Implementasi authentication dapat ditambahkan sesuai kebutuhan

## Pengembangan Selanjutnya

- [ ] Implementasi machine learning untuk improve accuracy
- [ ] Mobile app dengan React Native/Flutter
- [ ] Integration dengan payroll system
- [ ] Email notifications untuk keterlambatan
- [ ] Advanced reporting dengan charts dan analytics
- [ ] Multi-location support
- [ ] Cloud storage integration

## Kontribusi

1. Fork project ini
2. Buat branch fitur Anda (`git checkout -b fitur-baru`)
3. Commit perubahan Anda (`git commit -am 'Menambahkan fitur baru'`)
4. Push ke branch (`git push origin fitur-baru`)
5. Buat Pull Request

## Lisensi

Project ini open source dan dapat digunakan secara gratis.

## Support

Untuk pertanyaan dan support:
- Email: support@bengkel.com
- WhatsApp: +62 8xx-xxxx-xxxx

---

**Note**: Pastikan untuk mengikuti semua langkah instalasi dengan benar. Face recognition membutuhkan resource yang cukup, pastikan sistem Anda memenuhi persyaratan minimum.