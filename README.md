# 💰 DompetMHS

Aplikasi Pencatat Keuangan Mahasiswa Berbasis Web Menggunakan Python Flask dan SQLite.

## 📖 Deskripsi

DompetMHS adalah aplikasi manajemen keuangan pribadi yang dirancang khusus untuk membantu mahasiswa mencatat pemasukan dan pengeluaran secara terstruktur. Aplikasi ini dikembangkan menggunakan framework Flask dan database SQLite serta mengimplementasikan beberapa konsep Struktur Data untuk meningkatkan efisiensi pengelolaan data transaksi.

Melalui aplikasi ini, pengguna dapat memantau kondisi keuangan, melihat riwayat transaksi, mengelompokkan pengeluaran berdasarkan kategori, serta membatalkan transaksi yang salah menggunakan fitur Undo.

---

## 🎯 Latar Belakang

Mahasiswa sering mengalami kesulitan dalam mengelola keuangan karena:

* Tidak mengetahui ke mana uang digunakan setiap bulan.
* Catatan keuangan tersebar di berbagai media seperti catatan HP, WhatsApp, atau kertas.
* Tidak tersedia fitur riwayat transaksi yang terstruktur.
* Kesalahan input transaksi sulit diperbaiki tanpa merusak data sebelumnya.

DompetMHS hadir sebagai solusi untuk membantu mahasiswa mengelola keuangan secara lebih efektif dan terorganisir.

---

## ✨ Fitur Utama

* Pencatatan pemasukan dan pengeluaran
* Dashboard ringkasan keuangan
* Riwayat transaksi kronologis
* Filter transaksi berdasarkan kategori
* Sorting transaksi berdasarkan tanggal
* Kategori keuangan bertingkat
* Fitur Undo transaksi (seperti Ctrl + Z)
* Penyimpanan data secara persisten menggunakan SQLite

---

## 🛠️ Teknologi yang Digunakan

### Backend

* Python 3
* Flask

### Database

* SQLite

### Frontend

* HTML
* CSS
* JavaScript

### Version Control

* Git
* GitHub

---

## 📊 Implementasi Struktur Data

### Array

Digunakan untuk menyimpan dan mengelola seluruh data transaksi. Mendukung proses filter, sorting, dan perhitungan total pemasukan maupun pengeluaran.

### Stack

Digunakan untuk menyimpan riwayat aksi pengguna sehingga memungkinkan fitur Undo. Setiap transaksi yang ditambahkan atau dihapus akan disimpan ke dalam stack menggunakan prinsip LIFO (Last In First Out).

### Linked List

Digunakan untuk menampilkan riwayat transaksi secara kronologis. Transaksi terbaru selalu ditempatkan pada bagian paling atas sehingga akses data terbaru menjadi lebih cepat.

### Tree

Digunakan untuk menyusun kategori keuangan secara hierarkis, misalnya:

```text
Pengeluaran
├── Makanan
│   ├── Sarapan
│   └── Makan Siang
└── Transportasi

Pemasukan
├── Kiriman Orang Tua
└── Freelance
```

Struktur ini memudahkan pengelompokan dan analisis pengeluaran pengguna.

---

## 📂 Struktur Proyek

```text
DompetMHS/
│
├── app.py
├── database.py
├── data_structures.py
├── dompet.db
├── requirements.txt
│
├── templates/
│   └── index.html
│
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── app.js
```

---

## 🚀 Instalasi

### Clone Repository

```bash
git clone https://github.com/username/DompetMHS.git
cd DompetMHS
```

### Buat Virtual Environment

```bash
python -m venv venv
```

### Aktivasi Virtual Environment

Windows:

```bash
venv\Scripts\activate
```

Linux/MacOS:

```bash
source venv/bin/activate
```

### Install Dependency

```bash
pip install -r requirements.txt
```

---

## ▶️ Menjalankan Aplikasi

```bash
python app.py
```

Kemudian buka browser:

```text
http://127.0.0.1:5000
```

---

## 🧪 Pengujian

Seluruh implementasi struktur data telah diuji menggunakan berbagai skenario, termasuk sorting, filtering, undo transaksi, linked list traversal, dan tree aggregation dengan hasil seluruh pengujian berhasil dijalankan sesuai ekspektasi.

---

## 📚 Mata Kuliah

Praktik Struktur Data

Program Studi Pendidikan Teknik Informatika

Universitas Negeri Yogyakarta

---

## 👩‍💻 Pengembang

Aulia Rahma Wijayanti

Semester 2 – Pendidikan Teknik Informatika

Universitas Negeri Yogyakarta

---

## 📄 Lisensi

Proyek ini dibuat untuk keperluan pembelajaran dan tugas akademik pada mata kuliah Praktik Struktur Data.
