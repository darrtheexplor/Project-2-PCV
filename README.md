# Proyek 2 Pengolahan Citra dan Video
## Pengukuran Subjek dan Objek dengan Stereo Camera

## 1. Deskripsi Proyek

Proyek ini bertujuan untuk melakukan pengukuran dimensi 
subjek dan objek menggunakan stereo camera dengan 
memanfaatkan informasi kedalaman dari dua sudut pandang.

Subjek yang digunakan adalah manusia, sedangkan objek 
yang digunakan adalah papan dada (clipboard).

Program dikembangkan menggunakan Python dengan OpenCV 
dan NumPy sebagai library utama pengolahan citra dan 
perhitungan numerik.

Pengukuran yang dilakukan meliputi:

- Tinggi badan subjek.
- Lebar objek.
- Tinggi objek.
- Kedalaman subjek terhadap kamera.
- Kedalaman objek terhadap kamera.

Hasil pengukuran dibandingkan dengan ukuran sebenarnya 
untuk mengetahui tingkat kesalahan pengukuran.

## 2. Tujuan Proyek

1. Melakukan kalibrasi stereo camera secara mandiri.
2. Melakukan stereo rectification.
3. Menghasilkan disparity map.
4. Menghitung kedalaman berdasarkan disparity.
5. Mengukur dimensi subjek dan objek dalam satuan cm.
6. Mengevaluasi hasil pengukuran terhadap ukuran asli.

## 3. Library yang Digunakan

| Library | Fungsi |
|---|---|
| OpenCV | Kalibrasi, rectification, disparity, tracking, dan pengolahan video |
| NumPy | Operasi matriks dan perhitungan numerik |
| Pathlib | Pengelolaan lokasi file dan folder |

Instalasi library:

```bash
pip install -r requirements.txt
```

## 4. Struktur Proyek

```text
project2_stereo/
├── calibration/
│   ├── left/
│   ├── right/
│   ├── capture_calibration.py
│   ├── calibration.py
│   └── calibration_data.npz
├── src/
│   ├── rectification.py
│   ├── verify_rectification.py
│   ├── disparity.py
│   ├── show_disparity.py
│   ├── measurement.py
│   ├── record_video.py
│   ├── main.py
│   └── evaluation.py
├── videos/
│   └── recording.mp4
├── results/
│   ├── rectification_result.jpg
│   ├── rectification_comparison.jpg
│   ├── rectification_evaluation.csv
│   ├── disparity_map.jpg
│   ├── disparity_video.mp4
│   ├── output_video.mp4
│   ├── measurements.csv
│   └── evaluation.csv
├── requirements.txt
├── .gitignore
└── README.md
```

## 5. Alur Sistem

```mermaid
flowchart TD
    A[Pengambilan Foto Chessboard] --> B[Stereo Calibration]
    B --> C[Stereo Rectification]
    C --> D[Verifikasi Rectification]
    D --> E[Perekaman Video Stereo]
    E --> F[Pemisahan Frame Kiri dan Kanan]
    F --> G[Rectification Frame]
    G --> H[Disparity Map]
    H --> I[Rekonstruksi Koordinat 3D]
    I --> J[Pemilihan Titik Pengukuran]
    J --> K[Tracking Titik]
    K --> L[Pengukuran Subjek dan Objek]
    L --> M[Evaluasi Error]
```

## 6. Stereo Camera Calibration

Kalibrasi dilakukan menggunakan chessboard dengan 
konfigurasi sebagai berikut.

| Parameter | Nilai |
|---|---|
| Jumlah kotak chessboard | 10 x 7 |
| Inner corners | 9 x 6 |
| Jumlah inner corners | 54 |
| Ukuran sisi kotak | 25 mm |
| Pasangan foto kalibrasi final | 20 |
| Resolusi kamera kiri | 640 x 480 |
| Resolusi kamera kanan | 640 x 480 |

Pengambilan gambar chessboard dilakukan dengan 
memvariasikan posisi, jarak, dan kemiringan papan.

Kalibrasi menghasilkan parameter intrinsik dan 
ekstrinsik kamera yang digunakan dalam proses 
rectification dan rekonstruksi koordinat 3D.

Parameter hasil kalibrasi disimpan pada:

`calibration/calibration_data.npz`

### Percobaan Kalibrasi

| Percobaan | Pasangan Foto | Mean Error Rectification |
|---|---:|---:|
| Pertama | 30 | 1.8470 px |
| Kedua | 20 | 0.4042 px |
| Ketiga | 30 | 1.5826 px |
| Keempat | 22 | 1.7422 px |
| Final | 20 | 0.4042 px |

Berdasarkan percobaan tersebut, penambahan jumlah 
pasangan foto tidak selalu meningkatkan kualitas 
kalibrasi.

Konfigurasi final menggunakan 20 pasangan foto 
dengan mean error rectification terendah.

Pasangan foto yang digunakan adalah:

- pair_001 sampai pair_010
- pair_021 sampai pair_030

## 7. Stereo Rectification

Stereo rectification dilakukan untuk menyelaraskan 
gambar kamera kiri dan kanan sehingga titik-titik 
yang bersesuaian berada pada baris horizontal 
yang sama atau mendekati sama.

Proses ini mempermudah pencarian korespondensi 
piksel dalam perhitungan disparity.

### Hasil Verifikasi Rectification

| Parameter | Hasil |
|---|---:|
| Mean error sebelum rectification | 9.6920 px |
| Mean error setelah rectification | 0.4042 px |
| Maximum error setelah rectification | 6.3290 px |
| Penurunan error | 95.83% |

Rumus penurunan error:

```math
R = \frac{E_{before}-E_{after}}{E_{before}}\times100
```

Keterangan:

- R = persentase penurunan error.
- E_before = error sebelum rectification.
- E_after = error setelah rectification.

Hasil menunjukkan bahwa rectification berhasil 
mengurangi rata-rata perbedaan koordinat vertikal 
titik korespondensi.

### Dokumentasi Rectification

![Rectification Result](results/rectification_result.jpg)

[Data Evaluasi Rectification](results/rectification_evaluation.csv)

## 8. Perekaman Video Stereo

Perekaman dilakukan menggunakan dua sumber kamera 
yang mengambil gambar dari sudut pandang berbeda.

| Parameter | Konfigurasi |
|---|---|
| Kamera kiri | Camera index 1 |
| Kamera kanan | Camera index 2 |
| Resolusi per kamera | 640 x 480 |
| Resolusi video gabungan | 1280 x 480 |
| Target FPS | 30 |
| Format video | MP4 |
| Format penyimpanan | Side-by-side |
| Subjek | Manusia |
| Objek | Papan dada (clipboard) |

Kedua gambar disimpan berdampingan dalam satu 
file video untuk mempertahankan informasi dari 
masing-masing kamera.

Pengambilan frame dilakukan menggunakan grab() 
dan retrieve() untuk membantu mengurangi selisih 
waktu pengambilan gambar.

### Video Rekaman Asli

[Video Recording Stereo Camera](videos/recording.mp4)

## 9. Disparity Map

Disparity merupakan perbedaan posisi horizontal 
piksel yang bersesuaian pada gambar kiri dan kanan 
setelah proses rectification.

Disparity dihitung menggunakan metode Stereo 
Semi-Global Block Matching (StereoSGBM).

Rumus disparity:

```math
d = x_L - x_R
```

Keterangan:

- d = disparity dalam piksel.
- x_L = koordinat horizontal pada gambar kiri.
- x_R = koordinat horizontal pada gambar kanan.

Disparity digunakan untuk memperoleh informasi 
kedalaman objek.

Secara umum, objek yang lebih dekat memiliki 
disparity lebih besar dibandingkan objek yang 
lebih jauh.

### Dokumentasi Disparity Map

![Disparity Map](results/disparity_map.jpg)

[Video Disparity Map](results/disparity_video.mp4)

## 10. Depth Estimation

Kedalaman dapat dihitung berdasarkan hubungan 
antara focal length, baseline, dan disparity.

```math
Z = \frac{fB}{d}
```

Keterangan:

- Z = kedalaman objek terhadap kamera.
- f = focal length dalam piksel.
- B = baseline stereo camera.
- d = disparity dalam piksel.

Pada implementasi program, rekonstruksi koordinat 
3D dilakukan menggunakan matriks Q yang diperoleh 
dari proses stereo rectification.

```math
\begin{bmatrix}
X_h \\ Y_h \\ Z_h \\ W
\end{bmatrix}
=
Q
\begin{bmatrix}
x \\ y \\ d \\ 1
\end{bmatrix}
```

Koordinat homogen kemudian dikonversi menjadi 
koordinat tiga dimensi.

```math
(X,Y,Z)=
\left(
\frac{X_h}{W},
\frac{Y_h}{W},
\frac{Z_h}{W}
\right)
```

Koordinat hasil rekonstruksi digunakan untuk 
mengukur dimensi subjek dan objek.

## 11. Pengukuran Subjek dan Objek

Pengukuran dilakukan dengan memilih enam titik 
pada gambar hasil rectification.

| Titik | Posisi |
|---|---|
| 1 | Puncak kepala subjek |
| 2 | Bagian bawah kaki subjek |
| 3 | Tepi kiri papan |
| 4 | Tepi kanan papan |
| 5 | Tepi atas papan |
| 6 | Tepi bawah papan |

Pasangan titik pengukuran:

- Titik 1 dan 2: tinggi badan.
- Titik 3 dan 4: lebar papan.
- Titik 5 dan 6: tinggi papan.

Jarak antara dua titik tiga dimensi dihitung 
menggunakan Euclidean Distance.

```math
D = \sqrt{
(X_2-X_1)^2+
(Y_2-Y_1)^2+
(Z_2-Z_1)^2
}
```

Hasil pengukuran dalam milimeter dikonversi 
menjadi sentimeter.

```math
D_{cm}=\frac{D_{mm}}{10}
```

### Perbaikan Algoritma Pengukuran

Untuk meningkatkan kestabilan pengukuran, 
program menggunakan:

1. Median disparity pada area lokal.
2. Pengambilan sampel disparity sedikit ke dalam 
   permukaan objek.
3. Pemeriksaan konsistensi nilai disparity.
4. Lucas-Kanade Optical Flow untuk tracking titik.
5. Forward-backward checking untuk validasi tracking.
6. Tracking titik secara independen.
7. Penanganan pengukuran tidak valid sebagai N/A.

Seluruh frame yang berhasil dibaca tetap disimpan 
meskipun terdapat pengukuran yang tidak valid.

## 12. Hasil Pengukuran

Jumlah frame yang diproses pada percobaan final 
adalah 552 frame.

Nilai hasil pengukuran akhir menggunakan median 
dari pengukuran yang valid untuk mengurangi 
pengaruh nilai ekstrem.

### Perbandingan Ukuran

| Pengukuran | Ukuran Asli | Hasil Kamera | Error Absolut | Error (%) |
|---|---:|---:|---:|---:|
| Tinggi Badan | 163 cm | 164.19 cm | 1.19 cm | 0.73 |
| Lebar Papan | 24 cm | 24.37 cm | 0.37 cm | 1.56 |
| Tinggi Papan | 36 cm | 36.56 cm | 0.56 cm | 1.57 |

### Statistik Pengukuran

| Pengukuran | Median (cm) | Mean (cm) | Standar Deviasi (cm) |
|---|---:|---:|---:|
| Tinggi Badan | 164.19 | 164.01 | 4.39 |
| Lebar Papan | 24.37 | 35.07 | 35.95 |
| Tinggi Papan | 36.56 | 42.88 | 28.42 |

### Validitas Frame

| Pengukuran | Frame Valid | Total Frame | Validitas |
|---|---:|---:|---:|
| Tinggi Badan | 549 | 552 | 99.46% |
| Lebar Papan | 323 | 552 | 58.51% |
| Tinggi Papan | 467 | 552 | 84.60% |

### Video Hasil Pengukuran

[Video Hasil Pengukuran](results/output_video.mp4)

[Data Pengukuran Setiap Frame](results/measurements.csv)

## 13. Evaluasi Pengukuran

Evaluasi dilakukan dengan membandingkan hasil 
median pengukuran kamera terhadap ukuran 
sebenarnya yang diperoleh secara manual.

### Error Absolut

```math
E = |A-M|
```

### Percentage Error

```math
PE=\frac{|A-M|}{A}\times100
```

Keterangan:

- A = ukuran sebenarnya.
- M = median hasil pengukuran kamera.
- E = error absolut dalam cm.
- PE = persentase error.

### Mean Absolute Percentage Error (MAPE)

```math
MAPE=\frac{1}{n}
\sum_{i=1}^{n}
\left|
\frac{A_i-M_i}{A_i}
\right|\times100
```

Berdasarkan hasil evaluasi diperoleh:

```math
MAPE=\frac{0.73+1.56+1.57}{3}
```

```math
MAPE\approx1.29
```

**MAPE akhir: 1.29%**

MAPE tersebut dihitung berdasarkan median tiga 
dimensi pengukuran, bukan rata-rata error 
seluruh frame video.

[Data Hasil Evaluasi](results/evaluation.csv)

## 14. Analisis Hasil

Hasil rectification menunjukkan penurunan mean 
error dari 9.6920 piksel menjadi 0.4042 piksel 
dengan persentase penurunan sebesar 95.83%.

Hasil pengukuran menunjukkan bahwa median ukuran 
yang diperoleh menggunakan stereo camera mendekati 
ukuran sebenarnya.

Pengukuran tinggi badan menghasilkan error 
sebesar 0.73%, sedangkan lebar dan tinggi papan 
menghasilkan error masing-masing sebesar 1.56% 
dan 1.57%.

Nilai MAPE sebesar 1.29% menunjukkan bahwa median 
hasil pengukuran memiliki tingkat kesalahan 
relatif rendah terhadap ukuran sebenarnya.

Namun, standar deviasi pada pengukuran papan 
masih cukup tinggi. Hal ini menunjukkan adanya 
variasi dan nilai ekstrem pada beberapa frame.

Kemungkinan penyebabnya meliputi:

- Kesalahan korespondensi piksel.
- Permukaan objek yang minim tekstur.
- Perubahan posisi subjek atau objek.
- Ketidaktepatan tracking titik.
- Disparity yang tidak valid.
- Perbedaan waktu pengambilan frame kedua kamera.

Penggunaan median membantu mengurangi pengaruh 
nilai ekstrem terhadap hasil pengukuran akhir.

## 15. Keterbatasan Sistem

1. Pemilihan titik pengukuran awal masih dilakukan 
   secara manual.

2. Tracking dapat mengalami kegagalan ketika 
   subjek atau objek bergerak.

3. Pengambilan frame kedua kamera menggunakan 
   sinkronisasi software, bukan hardware.

4. Tidak seluruh frame menghasilkan pengukuran 
   dimensi yang valid.

5. Pengukuran ketebalan papan tidak dilakukan 
   karena dimensi tersebut tidak terlihat jelas 
   pada sudut pandang video.

6. Verifikasi rectification menggunakan pasangan 
   foto yang juga digunakan untuk kalibrasi, 
   sehingga belum merupakan pengujian independen.

7. Pengukuran tinggi badan menggunakan jarak 
   Euclidean antara titik kepala dan kaki, 
   sehingga merupakan estimasi tinggi badan.

8. MAPE yang rendah tidak menunjukkan bahwa 
   seluruh frame memiliki akurasi yang sama.

## 16. Cara Menjalankan Program

### Pengambilan Foto Kalibrasi

```bash
python calibration/capture_calibration.py
```

Tekan SPACE untuk menyimpan pasangan foto dan 
Q untuk keluar.

### Stereo Calibration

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

Tekan R untuk mulai merekam dan Q untuk 
mengakhiri perekaman.

### Disparity Map

```bash
python src/show_disparity.py
```

Tekan S untuk menyimpan gambar disparity.

### Pengukuran Subjek dan Objek

```bash
python src/main.py
```

Pilih enam titik pengukuran, kemudian tekan ENTER.

Tekan R apabila ingin memilih ulang titik dan 
N untuk melewati pemilihan titik sementara.

### Evaluasi Pengukuran

```bash
python src/evaluation.py
```

Masukkan ukuran asli subjek dan objek dalam cm.

## 17. Kesimpulan

Berdasarkan proyek yang telah dilakukan, stereo 
camera dapat digunakan untuk memperoleh informasi 
kedalaman serta melakukan estimasi dimensi subjek 
dan objek melalui pengolahan citra digital.

Stereo calibration dan rectification berhasil 
menghasilkan mean error rectification sebesar 
0.4042 piksel.

Sistem berhasil melakukan pengukuran tinggi 
badan, lebar papan, dan tinggi papan dengan 
memproses 552 frame video.

Hasil evaluasi terhadap median pengukuran 
menghasilkan MAPE sebesar 1.29%.

Meskipun masih terdapat variasi pengukuran dan 
kegagalan tracking pada beberapa frame, hasil 
akhir menunjukkan bahwa metode stereo vision 
dapat digunakan untuk estimasi dimensi fisik 
subjek dan objek.

## 18. Referensi

- OpenCV Documentation
  https://docs.opencv.org/

- OpenCV Camera Calibration and 3D Reconstruction
  https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html

- NumPy Documentation
  https://numpy.org/doc/