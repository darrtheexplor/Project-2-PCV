
# PROJECT 2
# Pengukuran Subjek dan Objek dengan Stereo Camera

## Identitas Mahasiswa

- Nama: [Dien Fadillah Prihardini]
- NRP: [5024241051]
- Mata Kuliah: Pengolahan Citra dan Video

## 1. Pendahuluan

Stereo vision merupakan metode pengolahan citra
yang menggunakan dua kamera untuk memperoleh
informasi kedalaman dan merekonstruksi koordinat
tiga dimensi suatu objek.

Proyek ini bertujuan untuk mengukur tinggi subjek
(manusia), dimensi objek yang dipegang, serta
kedalaman subjek dan objek terhadap kamera
menggunakan stereo camera.

Program dikembangkan menggunakan Python dengan
OpenCV dan NumPy sebagai library pengolahan
citra dan komputasi numerik.

## 2. Tujuan

1. Melakukan kalibrasi kamera kiri dan kanan.
2. Melakukan kalibrasi stereo camera.
3. Melakukan stereo rectification.
4. Menghasilkan disparity map dan depth map.
5. Mengukur tinggi subjek dalam sentimeter.
6. Mengukur panjang, lebar, dan tinggi objek.
7. Mengevaluasi hasil pengukuran terhadap
   ukuran sebenarnya.

## 3. Alat dan Bahan

### Hardware

- Stereo camera dari laboratorium
- Laptop
- Chessboard
- Penggaris atau meteran
- Objek pengukuran

### Software

- Python
- Visual Studio Code
- OpenCV
- NumPy
- GitHub

## 4. Spesifikasi Chessboard

| Parameter | Nilai |
|---|---|
| Jumlah kotak | 10 x 7 |
| Inner corners | 9 x 6 |
| Jumlah inner corners | 54 |
| Ukuran setiap kotak | 25 mm |
| Lebar chessboard | 250 mm |
| Tinggi chessboard | 175 mm |

## 5. Metodologi

### 5.1 Diagram Alir

```mermaid
flowchart TD
    A[Pengambilan Data Stereo Camera]
    B[Kalibrasi Kamera]
    C[Stereo Calibration]
    D[Stereo Rectification]
    E[Stereo Matching SGBM]
    F[Disparity Map]
    G[Depth dan Rekonstruksi 3D]
    H[Pengukuran Subjek dan Objek]
    I[Evaluasi Pengukuran]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

### 5.2 Kalibrasi Kamera

Kalibrasi dilakukan menggunakan chessboard
berukuran 10 x 7 kotak dengan ukuran setiap
kotak sebesar 25 mm.

OpenCV mendeteksi 54 titik sudut dalam chessboard
menggunakan fungsi findChessboardCorners.

Kalibrasi masing-masing kamera dilakukan
menggunakan fungsi calibrateCamera.

Kalibrasi stereo dilakukan menggunakan fungsi
stereoCalibrate untuk memperoleh hubungan
rotasi dan translasi antara kedua kamera.

### 5.3 Stereo Rectification

Stereo rectification digunakan untuk menyejajarkan
citra kamera kiri dan kanan sehingga titik yang
bersesuaian memiliki koordinat vertikal yang
sama atau mendekati sama.

Proses ini menggunakan fungsi stereoRectify,
initUndistortRectifyMap, dan remap.

Verifikasi dilakukan dengan menghitung rata-rata
selisih absolut koordinat Y titik chessboard.

### 5.4 Disparity dan Depth

Disparity merupakan selisih koordinat horizontal
titik yang bersesuaian pada citra kiri dan kanan.

$$
d = x_L - x_R
$$

Disparity dihitung menggunakan algoritma
Stereo Semi-Global Block Matching (SGBM).

Kedalaman dihitung menggunakan persamaan:

$$
Z = \frac{fB}{d}
$$

Keterangan:

- Z = kedalaman objek (mm)
- f = focal length (piksel)
- B = baseline (mm)
- d = disparity (piksel)

### 5.5 Rekonstruksi Koordinat 3D

Disparity map direproyeksikan menjadi koordinat
X, Y, dan Z menggunakan matriks Q hasil
kalibrasi stereo dan fungsi reprojectImageTo3D.

### 5.6 Pengukuran Subjek dan Objek

Pengukuran dilakukan menggunakan metode
semiotomatis dengan pemilihan enam titik
referensi pada video.

Titik referensi dilacak antarframe menggunakan
Lucas-Kanade Optical Flow.

Jarak antara dua titik tiga dimensi dihitung
menggunakan persamaan Euclidean:

$$
L = \sqrt{
(X_2-X_1)^2 +
(Y_2-Y_1)^2 +
(Z_2-Z_1)^2
}
$$

Hasil pengukuran dikonversi dari milimeter
menjadi sentimeter.

## 6. Implementasi Program

| File | Fungsi |
|---|---|
| calibration.py | Kalibrasi kamera dan stereo |
| capture_calibration.py | Pengambilan gambar chessboard |
| rectification.py | Stereo rectification |
| verify_rectification.py | Verifikasi rectification |
| disparity.py | Disparity dan rekonstruksi 3D |
| measurement.py | Pengukuran subjek dan objek |
| record_video.py | Perekaman video stereo |
| main.py | Integrasi pengolahan video |
| evaluation.py | Evaluasi hasil pengukuran |

## 7. Cara Menjalankan Program

### Instalasi Library

```bash
pip install -r requirements.txt
```

### Pengambilan Gambar Kalibrasi

```bash
python calibration/capture_calibration.py
```

### Kalibrasi Stereo Camera

```bash
python calibration/calibration.py
```

### Verifikasi Rectification

```bash
python src/verify_rectification.py
```

### Perekaman Video

```bash
python src/record_video.py
```

### Pengolahan Video

```bash
python src/main.py
```

### Evaluasi Pengukuran

```bash
python src/evaluation.py
```

## 8. Hasil dan Pembahasan

### 8.1 Hasil Kalibrasi

| Parameter | Hasil |
|---|---|
| Jumlah pasangan gambar valid | Belum tersedia |
| Resolusi kamera | Belum tersedia |
| RMS kamera kiri | Belum tersedia |
| RMS kamera kanan | Belum tersedia |
| RMS stereo | Belum tersedia |
| Focal length | Belum tersedia |
| Baseline | Belum tersedia |

### 8.2 Hasil Rectification

| Parameter | Hasil |
|---|---|
| Mean error sebelum rectification | Belum tersedia |
| Mean error sesudah rectification | Belum tersedia |
| Maximum error sesudah rectification | Belum tersedia |
| Persentase penurunan error | Belum tersedia |

<!-- Tambahkan rectification_comparison.jpg
setelah pengujian kamera asli. -->

### 8.3 Hasil Disparity dan Kedalaman

Hasil disparity map dan pengukuran kedalaman
akan ditambahkan setelah pengujian menggunakan
video stereo camera asli.

### 8.4 Hasil Pengukuran

| Parameter | Hasil Program |
|---|---|
| Tinggi subjek | Belum tersedia |
| Kedalaman subjek | Belum tersedia |
| Panjang objek | Belum tersedia |
| Lebar objek | Belum tersedia |
| Tinggi objek | Belum tersedia |
| Kedalaman objek | Belum tersedia |

## 9. Evaluasi

Evaluasi dilakukan dengan membandingkan median
hasil pengukuran pada frame yang valid dengan
ukuran sebenarnya yang diukur secara manual.

### Absolute Error

$$
E = |L_{program}-L_{asli}|
$$

### Percentage Error

```math
E = \frac{|L_{program}-L_{asli}|}{L_{asli}} \times 100
```

Hasil E dinyatakan dalam satuan persen (%).

### Tabel Evaluasi

| Parameter | Aktual (cm) | Program (cm) | Error (cm) | Error (%) |
|---|---|---|---|---|
| Tinggi subjek | - | - | - | - |
| Panjang objek | - | - | - | - |
| Lebar objek | - | - | - | - |
| Tinggi objek | - | - | - | - |

MAPE: Belum tersedia.

## 10. Dokumentasi Video

### Video Rekaman Stereo Camera

[Video asli](videos/recording.mp4)

### Video Hasil Pengukuran

[Video hasil pengolahan](results/output_video.mp4)

## 11. Analisis Keterbatasan

Beberapa faktor yang berpotensi memengaruhi
akurasi pengukuran adalah:

- Kualitas kalibrasi stereo camera.
- Pencahayaan dan resolusi video.
- Tekstur permukaan objek.
- Noise pada disparity map.
- Kesalahan pemilihan titik referensi.
- Kesalahan pelacakan titik antarframe.
- Perubahan posisi subjek dan objek.
- Occlusion pada bagian objek yang tidak terlihat.

## 12. Kesimpulan

Kesimpulan akhir akan ditambahkan berdasarkan
hasil pengujian stereo camera, pengukuran
subjek dan objek, serta evaluasi terhadap
ukuran sebenarnya.

## 13. Referensi

- OpenCV Documentation
  https://docs.opencv.org/
- NumPy Documentation
  https://numpy.org/doc/
