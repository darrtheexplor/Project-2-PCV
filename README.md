# PROJECT 2 – PENGOLAHAN CITRA DAN VIDEO
## Pengukuran Subjek dan Objek dengan Stereo Camera

https://drive.google.com/drive/folders/1s8yFnpzktccyAxmV8BwsKd9pSLaUbOwJ?usp=sharing

## 1. Deskripsi Proyek

Proyek ini bertujuan untuk melakukan pengukuran dimensi
subjek dan objek menggunakan stereo camera dengan
memanfaatkan informasi kedalaman dari dua sudut pandang
kamera yang berbeda.

Subjek yang digunakan adalah manusia, sedangkan objek
yang digunakan adalah papan dada (clipboard).

Program dikembangkan menggunakan bahasa pemrograman
Python dengan OpenCV dan NumPy sebagai library utama
untuk pengolahan citra dan perhitungan numerik.

Pengukuran yang dilakukan meliputi:

- Tinggi badan subjek.
- Lebar objek.
- Tinggi objek.
- Kedalaman subjek terhadap kamera.
- Kedalaman objek terhadap kamera.

Hasil pengukuran dibandingkan dengan ukuran sebenarnya
untuk mengetahui tingkat kesalahan pengukuran.

---

## 2. Tujuan Proyek

1. Melakukan kalibrasi stereo camera secara mandiri.
2. Mengetahui kualitas kalibrasi berdasarkan nilai RMS.
3. Melakukan stereo rectification.
4. Memverifikasi keselarasan titik korespondensi.
5. Menghasilkan disparity map.
6. Menghitung kedalaman berdasarkan disparity.
7. Mengukur dimensi subjek dan objek dalam satuan cm.
8. Mengevaluasi hasil pengukuran terhadap ukuran sebenarnya.

---

## 3. Library yang Digunakan

| Library | Fungsi |
|---|---|
| OpenCV | Kalibrasi, rectification, disparity, tracking, dan pengolahan video |
| NumPy | Operasi matriks dan perhitungan numerik |
| Pathlib | Pengelolaan lokasi file dan folder |

Pathlib merupakan modul standar Python, sedangkan
OpenCV dan NumPy merupakan library eksternal yang
digunakan dalam proses pengolahan citra.

Instalasi library:

```bash
pip install -r requirements.txt
```

---

## 4. Struktur Proyek

```text
project2_stereo/
├── calibration/
│   ├── left/
│   ├── right/
│   ├── capture_calibration.py
│   ├── calibration.py
│   └── calibration_data.npz
│
├── src/
│   ├── rectification.py
│   ├── verify_rectification.py
│   ├── disparity.py
│   ├── show_disparity.py
│   ├── measurement.py
│   ├── record_video.py
│   ├── main.py
│   └── evaluation.py
│
├── videos/
│   └── recording.mp4
│
├── results/
│   ├── rectification_result.jpg
│   ├── rectification_comparison.jpg
│   ├── rectification_evaluation.csv
│   ├── disparity_map.jpg
│   ├── disparity_video.mp4
│   ├── output_video.mp4
│   ├── measurements.csv
│   └── evaluation.csv
│
├── requirements.txt
├── .gitignore
└── README.md
```

### Fungsi Setiap Program

| Program | Fungsi |
|---|---|
| capture_calibration.py | Mengambil pasangan foto chessboard |
| calibration.py | Menghitung parameter kalibrasi kamera |
| rectification.py | Menyelaraskan gambar kiri dan kanan |
| verify_rectification.py | Mengevaluasi hasil rectification |
| disparity.py | Menyediakan fungsi perhitungan disparity dan depth |
| show_disparity.py | Menampilkan dan menyimpan disparity map |
| measurement.py | Modul pengukuran pada pengembangan awal |
| record_video.py | Merekam video menggunakan dua kamera |
| main.py | Menjalankan tracking, rekonstruksi 3D, dan pengukuran |
| evaluation.py | Menghitung statistik dan error pengukuran |

Pada implementasi final, fungsi pengukuran 3D yang
telah dikembangkan lebih lanjut ditempatkan langsung
di dalam main.py.

---

## 5. Alur Sistem

```mermaid
flowchart TD
    A[Pengambilan Foto Chessboard] --> B[Stereo Calibration]
    B --> C[Perhitungan RMS]
    B --> D[Stereo Rectification]
    D --> E[Verifikasi Rectification]
    E --> F[Perekaman Video Stereo]
    F --> G[Pemisahan Frame Kiri dan Kanan]
    G --> H[Rectification Frame]
    H --> I[Disparity Map]
    I --> J[Rekonstruksi Koordinat 3D]
    J --> K[Pemilihan Titik Pengukuran]
    K --> L[Tracking Titik]
    L --> M[Pengukuran Subjek dan Objek]
    M --> N[Penyimpanan Video dan Data CSV]
    N --> O[Evaluasi Error]
```

---

## 6. Stereo Camera Calibration

Kalibrasi kamera dilakukan untuk memperoleh parameter
intrinsik dan ekstrinsik dari kedua kamera.

Parameter intrinsik menggambarkan karakteristik internal
kamera, seperti focal length, principal point, dan
koefisien distorsi lensa.

Parameter ekstrinsik menggambarkan hubungan posisi
dan orientasi antara kamera kiri dan kamera kanan.

### 6.1 Konfigurasi Chessboard

| Parameter | Nilai |
|---|---|
| Jumlah kotak chessboard | 10 x 7 |
| Inner corners | 9 x 6 |
| Jumlah inner corners | 54 |
| Ukuran sisi kotak pada konfigurasi | 25 mm |
| Pasangan foto kalibrasi final | 20 |
| Resolusi kamera kiri | 640 x 480 |
| Resolusi kamera kanan | 640 x 480 |

Pengambilan gambar chessboard dilakukan dengan
memvariasikan posisi, jarak, dan kemiringan papan.

Setiap pasangan foto terdiri dari gambar yang diambil
oleh kamera kiri dan kamera kanan.

Foto yang memiliki kualitas korespondensi rendah
dipisahkan dari dataset kalibrasi final.

### 6.2 Parameter Hasil Kalibrasi

Parameter yang digunakan dalam proses stereo vision
meliputi:

| Parameter | Keterangan |
|---|---|
| K_left | Matriks intrinsik kamera kiri |
| K_right | Matriks intrinsik kamera kanan |
| D_left | Koefisien distorsi kamera kiri |
| D_right | Koefisien distorsi kamera kanan |
| R | Matriks rotasi antarkamera |
| T | Vektor translasi antarkamera |
| R1 dan R2 | Matriks rotasi rectification |
| P1 dan P2 | Matriks proyeksi kamera |
| Q | Matriks reproyeksi koordinat 3D |

Parameter hasil kalibrasi disimpan dalam file:

[Calibration Data](calibration/calibration_data.npz)

---

## 7. Root Mean Square Error (RMS)

Root Mean Square Error (RMS) digunakan untuk mengevaluasi
kualitas kalibrasi kamera berdasarkan perbedaan antara
koordinat titik chessboard yang terdeteksi dan koordinat
titik hasil reproyeksi.

Semakin kecil nilai RMS, semakin kecil kesalahan
reproyeksi antara titik pengamatan dan model kamera.

### 7.1 Rumus RMS

```math
RMS=\sqrt{\frac{1}{N}\sum_{i=1}^{N}
\left[(x_i-\hat{x}_i)^2+(y_i-\hat{y}_i)^2\right]}
```

Keterangan:

- N = jumlah pengamatan titik.
- x dan y = koordinat titik hasil deteksi.
- x̂ dan ŷ = koordinat titik hasil reproyeksi.
- RMS = kesalahan reproyeksi dalam satuan piksel.

### 7.2 Hasil RMS Kalibrasi

Berdasarkan hasil kalibrasi menggunakan 20 pasangan
foto chessboard, diperoleh nilai RMS sebagai berikut.

| Parameter | RMS Error |
|---|---:|
| RMS Left Camera | 1.4476 px |
| RMS Right Camera | 1.4671 px |
| RMS Stereo Camera | 1.4864 px |

Nilai RMS tersebut diperoleh dari hasil kalibrasi
OpenCV yang tersimpan dalam calibration_data.npz.

### 7.3 Analisis RMS

Hasil kalibrasi menunjukkan bahwa kamera kiri memiliki
RMS sebesar 1.4476 piksel, sedangkan kamera kanan
memiliki RMS sebesar 1.4671 piksel.

Kalibrasi stereo menghasilkan RMS sebesar 1.4864
piksel. Nilai tersebut menunjukkan bahwa masih terdapat
kesalahan reproyeksi pada model kalibrasi kamera.

Beberapa faktor yang dapat memengaruhi nilai RMS
antara lain:

- Ketepatan pendeteksian sudut chessboard.
- Kualitas dan ketajaman gambar.
- Variasi posisi chessboard.
- Distorsi lensa kamera.
- Pencahayaan saat pengambilan gambar.
- Ketidaksamaan waktu pengambilan gambar kedua kamera.

Meskipun nilai RMS masih dapat ditingkatkan, hasil
rectification dan pengukuran menunjukkan bahwa
parameter kalibrasi dapat digunakan untuk estimasi
dimensi subjek dan objek pada percobaan ini.

RMS reprojection error berbeda dengan rectification
error. RMS mengevaluasi kesalahan reproyeksi model
kalibrasi, sedangkan rectification error mengevaluasi
keselarasan vertikal titik korespondensi kedua kamera.

### 7.4 Percobaan Kalibrasi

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

Kualitas gambar dan ketepatan titik korespondensi
memiliki pengaruh terhadap hasil kalibrasi.

Konfigurasi final menggunakan 20 pasangan foto
dengan mean error rectification terendah pada
percobaan yang dilakukan.

Pasangan foto yang digunakan adalah:

- pair_001 sampai pair_010.
- pair_021 sampai pair_030.

---

## 8. Stereo Rectification

Stereo rectification merupakan proses penyelarasan
gambar kamera kiri dan kanan sehingga titik-titik
yang bersesuaian berada pada baris horizontal
yang sama atau mendekati sama.

Proses ini bertujuan untuk mempermudah pencarian
korespondensi piksel dalam perhitungan disparity.

### 8.1 Rumus Rectification Error

Kesalahan vertikal titik korespondensi dapat dihitung
menggunakan selisih koordinat vertikal pada gambar
kamera kiri dan kamera kanan.

```math
e_i=|y_{L,i}-y_{R,i}|
```

Rata-rata kesalahan vertikal:

```math
E=\frac{1}{N}\sum_{i=1}^{N}e_i
```

Keterangan:

- y_L = koordinat vertikal titik pada gambar kiri.
- y_R = koordinat vertikal titik pada gambar kanan.
- e = selisih koordinat vertikal.
- N = jumlah pasangan titik korespondensi.
- E = rata-rata kesalahan vertikal.

### 8.2 Hasil Verifikasi Rectification

| Parameter | Hasil |
|---|---:|
| Mean error sebelum rectification | 9.6920 px |
| Mean error setelah rectification | 0.4042 px |
| Maximum error setelah rectification | 6.3290 px |
| Penurunan error | 95.83% |

Rumus persentase penurunan error:

```math
R=\frac{E_{before}-E_{after}}{E_{before}}\times100
```

Keterangan:

- R = persentase penurunan error.
- E_before = error sebelum rectification.
- E_after = error setelah rectification.

### 8.3 Hasil Setiap Pasangan Foto

| Pasangan Foto | Before (px) | After (px) |
|---|---:|---:|
| pair_001 | 8.9344 | 0.3160 |
| pair_002 | 8.8309 | 0.2838 |
| pair_003 | 10.9704 | 0.3124 |
| pair_004 | 8.7800 | 0.1155 |
| pair_005 | 11.3122 | 0.5265 |
| pair_006 | 8.5614 | 0.3725 |
| pair_007 | 11.3423 | 0.2211 |
| pair_008 | 6.8715 | 0.2035 |
| pair_009 | 8.6461 | 0.1410 |
| pair_010 | 9.3561 | 0.3632 |
| pair_021 | 11.3783 | 0.9764 |
| pair_022 | 8.0860 | 0.3187 |
| pair_023 | 6.7883 | 0.5116 |
| pair_024 | 13.0463 | 1.4081 |
| pair_025 | 9.8716 | 0.7465 |
| pair_026 | 9.9985 | 0.4713 |
| pair_027 | 10.7042 | 0.3037 |
| pair_028 | 11.9381 | 0.1761 |
| pair_029 | 8.0447 | 0.0946 |
| pair_030 | 10.3790 | 0.2208 |
| **Mean** | **9.6920** | **0.4042** |

Hasil tersebut menunjukkan bahwa proses rectification
berhasil mengurangi rata-rata perbedaan koordinat
vertikal titik korespondensi sebesar 95.83%.

Meskipun rata-rata error berada di bawah 0.5 piksel,
masih terdapat beberapa titik dengan kesalahan
vertikal yang lebih besar.

### 8.4 Dokumentasi Rectification

#### Perbandingan Sebelum dan Sesudah Rectification

![Rectification Comparison](results/rectification_comparison.jpg)

#### Hasil Rectification pada Video

![Rectification Result](results/rectification_result.jpg)

[Data Evaluasi Rectification](results/rectification_evaluation.csv)

---

## 9. Perekaman Video Stereo

Perekaman dilakukan menggunakan dua sumber kamera yang
mengambil gambar dari sudut pandang berbeda.

Kedua gambar disimpan berdampingan dalam satu file
video untuk mempertahankan informasi stereo.

### 9.1 Konfigurasi Perekaman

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

Pengambilan frame dilakukan menggunakan fungsi grab()
dan retrieve() untuk membantu mengurangi selisih waktu
pengambilan gambar antarkamera.

Preview perekaman menggunakan gambar kamera kiri
sebagai acuan visual, sedangkan kedua kamera tetap
digunakan dalam proses perekaman.

Data dari kamera kiri dan kanan kemudian digunakan
secara bersamaan dalam proses perhitungan disparity
dan rekonstruksi koordinat 3D.

### 9.2 Video Rekaman Asli

[Video Recording Stereo Camera](videos/recording.mp4)

---

## 10. Disparity Map

Disparity merupakan perbedaan posisi horizontal piksel
yang bersesuaian pada gambar kamera kiri dan kanan
setelah proses stereo rectification.

Disparity dihitung menggunakan metode Stereo
Semi-Global Block Matching (StereoSGBM).

### 10.1 Konfigurasi StereoSGBM

| Parameter | Nilai |
|---|---:|
| Minimum disparity | 0 |
| Number of disparities | 128 |
| Block size | 5 |

### 10.2 Rumus Disparity

```math
d=x_L-x_R
```

Keterangan:

- d = disparity dalam piksel.
- x_L = koordinat horizontal pada gambar kiri.
- x_R = koordinat horizontal pada gambar kanan.

Secara umum, objek yang lebih dekat terhadap kamera
memiliki disparity lebih besar dibandingkan objek
yang berada lebih jauh.

Disparity yang tidak valid tidak digunakan dalam
perhitungan kedalaman.

### 10.3 Dokumentasi Disparity Map

![Disparity Map](results/disparity_map.jpg)

[Video Disparity Map](results/disparity_video.mp4)

---

## 11. Depth Estimation

Kedalaman objek dapat diperoleh berdasarkan hubungan
antara focal length, baseline, dan disparity.

Pada model stereo ter-rectification dengan principal
point horizontal yang sama, hubungan tersebut dapat
dituliskan sebagai berikut.

```math
Z=\frac{fB}{d}
```

Keterangan:

- Z = kedalaman objek terhadap kamera.
- f = focal length dalam piksel.
- B = baseline stereo camera.
- d = disparity dalam piksel.

Baseline merupakan jarak antara pusat optik kamera
kiri dan kamera kanan.

Rumus baseline berdasarkan vektor translasi:

```math
B=\sqrt{T_x^2+T_y^2+T_z^2}
```

### 11.1 Rekonstruksi Koordinat 3D

Pada implementasi program, rekonstruksi koordinat
3D dilakukan menggunakan matriks Q yang diperoleh
dari proses stereo rectification.

```math
\begin{bmatrix}
X_h\\
Y_h\\
Z_h\\
W
\end{bmatrix}
=
Q
\begin{bmatrix}
x\\
y\\
d\\
1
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

Koordinat X, Y, dan Z digunakan untuk menghitung
dimensi fisik subjek dan objek.

Koordinat Z menunjukkan kedalaman sepanjang sumbu
optik kamera hasil rectification.

---

## 12. Pengukuran Subjek dan Objek

Pengukuran dilakukan dengan memilih enam titik
pada gambar kamera kiri yang telah melalui proses
stereo rectification.

### 12.1 Pemilihan Titik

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

Ketebalan papan tidak diukur karena dimensi tersebut
tidak terlihat jelas dari sudut pandang video.

### 12.2 Rumus Pengukuran

Jarak antara dua titik tiga dimensi dihitung
menggunakan Euclidean Distance.

```math
D=\sqrt{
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

### 12.3 Perbaikan Algoritma Pengukuran

Untuk meningkatkan kestabilan pengukuran, program
menggunakan beberapa metode berikut.

1. Median disparity pada area lokal.

   Nilai disparity diperoleh dari sejumlah piksel
   di sekitar titik pengukuran untuk mengurangi
   pengaruh nilai ekstrem.

2. Pengambilan sampel ke dalam permukaan objek.

   Sampel disparity diambil sedikit ke arah dalam
   objek untuk mengurangi kemungkinan penggunaan
   kedalaman latar belakang.

3. Pemeriksaan konsistensi disparity.

   Nilai disparity yang digunakan harus memenuhi
   pemeriksaan jumlah sampel dan konsistensi lokal.

4. Lucas-Kanade Optical Flow.

   Metode ini digunakan untuk melacak perpindahan
   titik pengukuran dari satu frame ke frame berikutnya.

5. Forward-backward checking.

   Pemeriksaan dilakukan untuk membantu mendeteksi
   kesalahan pelacakan titik.

6. Tracking titik secara independen.

   Kegagalan tracking pada satu titik tidak secara
   langsung membatalkan seluruh dimensi pengukuran.

7. Penanganan pengukuran tidak valid.

   Pengukuran yang gagal memperoleh informasi
   kedalaman ditandai sebagai N/A.

8. Pemrosesan video secara menyeluruh.

   Frame yang berhasil dibaca tetap disimpan meskipun
   terdapat dimensi pengukuran yang tidak valid.

### 12.4 Tampilan Hasil Pengukuran

Video hasil akhir menampilkan satu sudut pandang
kamera kiri yang dilengkapi informasi pengukuran
berdasarkan data stereo dari kedua kamera.

Informasi yang ditampilkan meliputi:

- Body Height.
- Board Width.
- Board Height.
- Subject Z.
- Board Z.
- Nomor frame.
- Status tracking.
- Progres pemrosesan.

---

## 13. Hasil Pengukuran

Jumlah frame yang diproses pada percobaan final
adalah 552 frame.

Nilai pengukuran akhir menggunakan median dari
pengukuran yang valid untuk mengurangi pengaruh
nilai ekstrem.

### 13.1 Ukuran Sebenarnya

Ukuran sebenarnya diperoleh melalui pengukuran
manual menggunakan alat ukur.

| Pengukuran | Ukuran Asli |
|---|---:|
| Tinggi badan | 163 cm |
| Lebar papan | 24 cm |
| Tinggi papan | 36 cm |

### 13.2 Hasil Pengukuran Stereo Camera

| Pengukuran | Ukuran Asli | Hasil Kamera | Error Absolut | Error (%) |
|---|---:|---:|---:|---:|
| Tinggi Badan | 163 cm | 164.19 cm | 1.19 cm | 0.73 |
| Lebar Papan | 24 cm | 24.37 cm | 0.37 cm | 1.56 |
| Tinggi Papan | 36 cm | 36.56 cm | 0.56 cm | 1.57 |

Persentase error diperoleh dari nilai pengukuran
sebelum pembulatan pada tampilan hasil evaluasi.

### 13.3 Statistik Pengukuran

| Pengukuran | Median (cm) | Mean (cm) | Standar Deviasi (cm) |
|---|---:|---:|---:|
| Tinggi Badan | 164.19 | 164.01 | 4.39 |
| Lebar Papan | 24.37 | 35.07 | 35.95 |
| Tinggi Papan | 36.56 | 42.88 | 28.42 |

### 13.4 Validitas Frame

| Pengukuran | Frame Valid | Total Frame Diproses | Validitas |
|---|---:|---:|---:|
| Tinggi Badan | 549 | 552 | 99.46% |
| Lebar Papan | 323 | 552 | 58.51% |
| Tinggi Papan | 467 | 552 | 84.60% |

Frame valid merupakan frame yang menghasilkan nilai
pengukuran positif dan tidak mengandung NaN atau Inf.

Status valid secara numerik tidak menjamin bahwa
hasil pengukuran pada frame tersebut sudah akurat.

### 13.5 Video Hasil Pengukuran

[Video Hasil Pengukuran](results/output_video.mp4)

[Data Pengukuran Setiap Frame](results/measurements.csv)

---

## 14. Evaluasi Pengukuran

Evaluasi dilakukan dengan membandingkan hasil median
pengukuran kamera terhadap ukuran sebenarnya yang
diperoleh secara manual.

### 14.1 Error Absolut

```math
E=|A-M|
```

Keterangan:

- A = ukuran sebenarnya.
- M = median hasil pengukuran kamera.
- E = error absolut dalam satuan cm.

### 14.2 Percentage Error

```math
PE=\frac{|A-M|}{A}\times100
```

Keterangan:

- PE = persentase error.
- A = ukuran sebenarnya.
- M = median hasil pengukuran kamera.

### 14.3 Mean Absolute Percentage Error (MAPE)

```math
MAPE=\frac{1}{n}\sum_{i=1}^{n}
\left|\frac{A_i-M_i}{A_i}\right|\times100
```

Keterangan:

- n = jumlah dimensi yang berhasil dievaluasi.
- A = ukuran sebenarnya.
- M = median hasil pengukuran kamera.

Berdasarkan hasil evaluasi diperoleh:

```math
MAPE=\frac{0.73+1.56+1.57}{3}
```

```math
MAPE\approx1.29
```

**MAPE akhir: 1.29%**

MAPE tersebut merupakan rata-rata persentase kesalahan
dari median tiga dimensi pengukuran, bukan rata-rata
kesalahan seluruh frame video.

### 14.4 Rumus Validitas Frame

```math
V=\frac{N_{valid}}{N_{processed}}\times100
```

Keterangan:

- V = persentase validitas frame.
- N_valid = jumlah frame dengan pengukuran valid.
- N_processed = jumlah frame yang diproses.

### 14.5 Data Hasil Evaluasi

[Hasil Evaluasi Pengukuran](results/evaluation.csv)

---

## 15. Analisis Hasil

### 15.1 Analisis Kalibrasi

Hasil kalibrasi menggunakan 20 pasangan foto chessboard
menghasilkan RMS kamera kiri sebesar 1.4476 piksel,
RMS kamera kanan sebesar 1.4671 piksel, dan RMS stereo
sebesar 1.4864 piksel.

Nilai RMS tersebut menunjukkan bahwa masih terdapat
kesalahan reproyeksi pada hasil kalibrasi.

Penambahan jumlah foto kalibrasi tidak selalu
menghasilkan parameter kamera yang lebih baik.
Hal tersebut terlihat dari percobaan menggunakan
30 dan 22 pasangan foto yang menghasilkan mean
rectification error lebih tinggi.

Oleh karena itu, konfigurasi final menggunakan
20 pasangan foto yang memberikan hasil rectification
terbaik pada percobaan yang dilakukan.

### 15.2 Analisis Rectification

Proses rectification berhasil menurunkan rata-rata
kesalahan vertikal titik korespondensi dari 9.6920
piksel menjadi 0.4042 piksel.

Persentase penurunan error sebesar 95.83% menunjukkan
bahwa gambar kiri dan kanan menjadi lebih sejajar
setelah proses rectification.

Namun, maximum error sebesar 6.3290 piksel menunjukkan
bahwa masih terdapat beberapa titik korespondensi
dengan kesalahan relatif besar.

### 15.3 Analisis Pengukuran Tinggi Badan

Tinggi badan sebenarnya adalah 163 cm, sedangkan
median hasil pengukuran stereo camera sebesar
164.19 cm.

Error absolut yang diperoleh sebesar 1.19 cm
dengan persentase error 0.73%.

Pengukuran tinggi badan memiliki validitas sebesar
99.46%, yaitu 549 dari 552 frame yang diproses.

Hasil tersebut menunjukkan bahwa pengukuran tinggi
badan relatif konsisten dibandingkan pengukuran
dimensi papan pada percobaan ini.

### 15.4 Analisis Pengukuran Lebar Papan

Lebar papan sebenarnya adalah 24 cm, sedangkan
median hasil pengukuran kamera sebesar 24.37 cm.

Persentase error yang diperoleh sebesar 1.56%.

Meskipun median pengukuran mendekati ukuran
sebenarnya, nilai rata-rata sebesar 35.07 cm
dan standar deviasi sebesar 35.95 cm menunjukkan
adanya variasi dan nilai ekstrem pada beberapa frame.

Validitas pengukuran lebar papan sebesar 58.51%
menunjukkan bahwa tidak seluruh frame dapat
menghasilkan pengukuran yang valid.

### 15.5 Analisis Pengukuran Tinggi Papan

Tinggi papan sebenarnya adalah 36 cm, sedangkan
median hasil pengukuran kamera sebesar 36.56 cm.

Persentase error yang diperoleh sebesar 1.57%.

Standar deviasi sebesar 28.42 cm menunjukkan bahwa
masih terdapat variasi pengukuran yang cukup besar
pada beberapa frame.

Validitas pengukuran tinggi papan sebesar 84.60%,
yaitu 467 dari 552 frame yang diproses.

### 15.6 Analisis Keseluruhan

Hasil evaluasi menghasilkan MAPE sebesar 1.29%
berdasarkan median tiga dimensi pengukuran.

Penggunaan median membantu mengurangi pengaruh
nilai ekstrem sehingga hasil akhir lebih
representatif terhadap kumpulan data pengukuran.

Beberapa faktor yang kemungkinan memengaruhi
kesalahan pengukuran antara lain:

- Kesalahan korespondensi piksel.
- Permukaan objek yang minim tekstur.
- Ketidaktepatan pemilihan titik pengukuran.
- Kegagalan tracking titik.
- Perubahan posisi subjek atau objek.
- Disparity yang tidak valid.
- Pengaruh kedalaman latar belakang.
- Ketidaksamaan waktu pengambilan frame kedua kamera.

MAPE yang rendah menunjukkan bahwa median pengukuran
mendekati ukuran sebenarnya, tetapi tidak menunjukkan
bahwa seluruh frame memiliki tingkat akurasi yang sama.

---

## 16. Keterbatasan Sistem

1. Pemilihan titik pengukuran awal masih dilakukan
   secara manual.

2. Tracking titik dapat mengalami kegagalan ketika
   subjek atau objek bergerak.

3. Pengambilan frame kedua kamera menggunakan
   sinkronisasi software, bukan hardware.

4. Tidak seluruh frame menghasilkan pengukuran
   yang valid.

5. Pengukuran ketebalan papan tidak dilakukan
   karena dimensi tersebut tidak terlihat jelas.

6. Verifikasi rectification menggunakan pasangan
   foto yang juga digunakan dalam proses kalibrasi,
   sehingga belum merupakan pengujian independen.

7. Pengukuran tinggi badan menggunakan jarak Euclidean
   antara titik kepala dan kaki, sehingga merupakan
   estimasi tinggi badan.

8. Pengukuran papan masih memiliki standar deviasi
   yang relatif tinggi akibat variasi dan nilai ekstrem.

9. Pengambilan disparity dari area lokal mengasumsikan
   bahwa kedalaman sampel tersebut mewakili kedalaman
   titik pengukuran.

10. Pengujian dilakukan pada subjek dan objek dengan
    kondisi perekaman tertentu, sehingga hasilnya
    belum dapat digeneralisasi pada seluruh kondisi.

---

## 17. Cara Menjalankan Program

### 17.1 Clone Repository

```bash
git clone https://github.com/darrtheexplor/Project-2-PCV.git
cd Project-2-PCV
```

### 17.2 Membuat Virtual Environment

```powershell
python -m venv .venv
```

Aktifkan virtual environment pada Windows PowerShell.

```powershell
.\.venv\Scripts\Activate.ps1
```

### 17.3 Instalasi Library

```bash
pip install -r requirements.txt
```

### 17.4 Pengambilan Foto Kalibrasi

Hubungkan stereo camera, kemudian jalankan:

```bash
python calibration/capture_calibration.py
```

Kontrol:

| Tombol | Fungsi |
|---|---|
| SPACE | Menyimpan pasangan foto |
| Q | Keluar |

### 17.5 Stereo Calibration

```bash
python calibration/calibration.py
```

Program menghasilkan calibration_data.npz yang berisi
parameter kalibrasi stereo camera.

### 17.6 Menampilkan Hasil RMS

```bash
python -c "import numpy as np; d=np.load('calibration/calibration_data.npz'); print('\n'.join(f'{k}: {d[k]}' for k in d.files if 'rms' in k.lower()))"
```

Hasil:

```text
rms_left: 1.447585630824592
rms_right: 1.4670569481458036
rms_stereo: 1.4864142379739396
```

### 17.7 Verifikasi Rectification

```bash
python src/verify_rectification.py
```

Program menghasilkan evaluasi kesalahan vertikal
sebelum dan sesudah rectification.

### 17.8 Perekaman Video Stereo

```bash
python src/record_video.py
```

Kontrol:

| Tombol | Fungsi |
|---|---|
| R | Mulai merekam |
| Q | Berhenti dan menyimpan video |

Video disimpan pada:

`videos/recording.mp4`

### 17.9 Disparity Map

```bash
python src/show_disparity.py
```

Kontrol:

| Tombol | Fungsi |
|---|---|
| S | Menyimpan gambar disparity |
| Q | Mengakhiri pemrosesan |

Hasil disimpan pada:

- results/disparity_map.jpg
- results/disparity_video.mp4

### 17.10 Pengukuran Subjek dan Objek

```bash
python src/main.py
```

Pilih enam titik pengukuran secara berurutan:

1. Puncak kepala.
2. Bagian bawah kaki.
3. Tepi kiri papan.
4. Tepi kanan papan.
5. Tepi atas papan.
6. Tepi bawah papan.

Tekan ENTER untuk memulai pengukuran.

Kontrol:

| Tombol | Fungsi |
|---|---|
| ENTER | Konfirmasi titik |
| R | Reset atau pilih ulang titik |
| N | Melewati pemilihan titik sementara |
| ESC | Menghentikan program pada window utama |

Biarkan program memproses video sampai selesai.

Hasil disimpan pada:

- results/output_video.mp4
- results/measurements.csv

### 17.11 Evaluasi Pengukuran

```bash
python src/evaluation.py
```

Masukkan ukuran sebenarnya dalam satuan cm.

```text
Tinggi Badan asli (cm): 163
Lebar Papan asli (cm): 24
Tinggi Papan asli (cm): 36
```

Hasil evaluasi disimpan pada:

`results/evaluation.csv`

### 17.12 Menampilkan Video Hasil

Pada Windows PowerShell:

```powershell
Start-Process .\results\output_video.mp4
```

Menampilkan video disparity:

```powershell
Start-Process .\results\disparity_video.mp4
```

Untuk menjalankan pengukuran menggunakan rekaman yang
sudah tersedia, pengguna dapat langsung menjalankan
show_disparity.py, main.py, dan evaluation.py tanpa
melakukan kalibrasi dan perekaman ulang.

---

## 18. Ringkasan Hasil Akhir

| Parameter | Hasil Akhir |
|---|---:|
| Pasangan Foto Kalibrasi | 20 |
| RMS Left Camera | 1.4476 px |
| RMS Right Camera | 1.4671 px |
| RMS Stereo Camera | 1.4864 px |
| Mean Error Before Rectification | 9.6920 px |
| Mean Error After Rectification | 0.4042 px |
| Maximum Error After Rectification | 6.3290 px |
| Rectification Error Reduction | 95.83% |
| Total Processed Frames | 552 |
| Tinggi Badan Asli | 163 cm |
| Tinggi Badan Hasil Kamera | 164.19 cm |
| Lebar Papan Asli | 24 cm |
| Lebar Papan Hasil Kamera | 24.37 cm |
| Tinggi Papan Asli | 36 cm |
| Tinggi Papan Hasil Kamera | 36.56 cm |
| Error Tinggi Badan | 0.73% |
| Error Lebar Papan | 1.56% |
| Error Tinggi Papan | 1.57% |
| **MAPE** | **1.29%** |

---

## 19. Kesimpulan

Berdasarkan proyek yang telah dilakukan, stereo camera
dapat digunakan untuk memperoleh informasi kedalaman
dan melakukan estimasi dimensi subjek serta objek
melalui pengolahan citra digital.

Kalibrasi menggunakan 20 pasangan foto chessboard
menghasilkan RMS kamera kiri sebesar 1.4476 piksel,
RMS kamera kanan sebesar 1.4671 piksel, dan RMS
stereo sebesar 1.4864 piksel.

Proses stereo rectification berhasil menurunkan
rata-rata kesalahan vertikal titik korespondensi
dari 9.6920 piksel menjadi 0.4042 piksel dengan
persentase penurunan error sebesar 95.83%.

Sistem berhasil melakukan pengukuran tinggi badan,
lebar papan, dan tinggi papan dengan memproses
552 frame video.

Hasil evaluasi terhadap median pengukuran
menghasilkan persentase error sebesar 0.73%
untuk tinggi badan, 1.56% untuk lebar papan,
dan 1.57% untuk tinggi papan.

Secara keseluruhan, diperoleh MAPE sebesar 1.29%.

Meskipun masih terdapat variasi pengukuran dan
kegagalan tracking pada beberapa frame, hasil
median pengukuran menunjukkan bahwa metode stereo
vision dapat digunakan untuk estimasi dimensi
fisik subjek dan objek pada kondisi pengujian ini.

---

## 20. Referensi

1. OpenCV Documentation  
   https://docs.opencv.org/

2. OpenCV Camera Calibration and 3D Reconstruction  
   https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html

3. OpenCV StereoSGBM  
   https://docs.opencv.org/4.x/d2/d85/classcv_1_1StereoSGBM.html

4. OpenCV Optical Flow  
   https://docs.opencv.org/4.x/d4/dee/tutorial_optical_flow.html

5. NumPy Documentation  
   https://numpy.org/doc/

---

**Project 2 – Pengolahan Citra dan Video**

**Stereo Camera Measurement using OpenCV and NumPy**
