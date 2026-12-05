
import cv2
import numpy as np
from pathlib import Path

# ==========================================
# 1. KONFIGURASI
# ==========================================

CHESSBOARD_SIZE = (9, 6)
SQUARE_SIZE = 25.0  # milimeter

BASE_DIR = Path(__file__).resolve().parent

LEFT_DIR = BASE_DIR / "left"
RIGHT_DIR = BASE_DIR / "right"
OUTPUT_FILE = BASE_DIR / "calibration_data.npz"

criteria = (
    cv2.TERM_CRITERIA_EPS +
    cv2.TERM_CRITERIA_MAX_ITER,
    100,
    0.001
)

# ==========================================
# 2. KOORDINAT CHESSBOARD 3D
# ==========================================

objp = np.zeros(
    (CHESSBOARD_SIZE[0] * CHESSBOARD_SIZE[1], 3),
    np.float32
)

objp[:, :2] = np.mgrid[
    0:CHESSBOARD_SIZE[0],
    0:CHESSBOARD_SIZE[1]
].T.reshape(-1, 2)

objp *= SQUARE_SIZE

objpoints = []
imgpoints_left = []
imgpoints_right = []

# ==========================================
# 3. MEMBACA GAMBAR KALIBRASI
# ==========================================

extensions = {".jpg", ".jpeg", ".png", ".bmp"}

left_images = {
    p.stem: p for p in LEFT_DIR.iterdir()
    if p.suffix.lower() in extensions
}

right_images = {
    p.stem: p for p in RIGHT_DIR.iterdir()
    if p.suffix.lower() in extensions
}

pairs = sorted(left_images.keys() & right_images.keys())

print("=== STEREO CAMERA CALIBRATION ===")
print("Chessboard:", CHESSBOARD_SIZE)
print("Square size:", SQUARE_SIZE, "mm")
print("Pasangan gambar:", len(pairs))

if not pairs:
    print("Belum ada pasangan gambar kalibrasi.")
    print("Masukkan gambar ke folder left dan right.")
    raise SystemExit

image_size = None

# ==========================================
# 4. DETEKSI CHESSBOARD
# ==========================================

for name in pairs:

    img_left = cv2.imread(str(left_images[name]))
    img_right = cv2.imread(str(right_images[name]))

    if img_left is None or img_right is None:
        print(f"[SKIP] {name}: gambar tidak terbaca")
        continue

    gray_left = cv2.cvtColor(
        img_left, cv2.COLOR_BGR2GRAY
    )

    gray_right = cv2.cvtColor(
        img_right, cv2.COLOR_BGR2GRAY
    )

    if gray_left.shape != gray_right.shape:
        print(f"[SKIP] {name}: resolusi berbeda")
        continue

    current_size = gray_left.shape[::-1]

    if image_size is not None and current_size != image_size:
        print(f"[SKIP] {name}: resolusi tidak konsisten")
        continue

    ret_left, corners_left = cv2.findChessboardCorners(
        gray_left, CHESSBOARD_SIZE, None
    )

    ret_right, corners_right = cv2.findChessboardCorners(
        gray_right, CHESSBOARD_SIZE, None
    )

    if ret_left and ret_right:

        corners_left = cv2.cornerSubPix(
            gray_left, corners_left,
            (11, 11), (-1, -1), criteria
        )

        corners_right = cv2.cornerSubPix(
            gray_right, corners_right,
            (11, 11), (-1, -1), criteria
        )

        objpoints.append(objp.copy())
        imgpoints_left.append(corners_left)
        imgpoints_right.append(corners_right)

        image_size = current_size

        print(f"[OK] {name}: chessboard terdeteksi")

        cv2.drawChessboardCorners(
            img_left, CHESSBOARD_SIZE,
            corners_left, ret_left
        )

        cv2.drawChessboardCorners(
            img_right, CHESSBOARD_SIZE,
            corners_right, ret_right
        )

        preview = np.hstack((img_left, img_right))

        scale = min(1.0, 1200 / preview.shape[1])

        preview = cv2.resize(
            preview, None, fx=scale, fy=scale
        )

        cv2.imshow("Chessboard Detection", preview)
        cv2.waitKey(300)

    else:
        print(f"[FAIL] {name}: chessboard tidak terdeteksi")

cv2.destroyAllWindows()

print("Pasangan valid:", len(objpoints))

if len(objpoints) < 10:
    print("Data belum cukup untuk kalibrasi.")
    print("Gunakan minimal 10 pasangan valid.")
    raise SystemExit

# ==========================================
# 5. KALIBRASI KAMERA KIRI
# ==========================================

rms_left, K_left, D_left, _, _ = cv2.calibrateCamera(
    objpoints,
    imgpoints_left,
    image_size,
    None,
    None
)

# ==========================================
# 6. KALIBRASI KAMERA KANAN
# ==========================================

rms_right, K_right, D_right, _, _ = cv2.calibrateCamera(
    objpoints,
    imgpoints_right,
    image_size,
    None,
    None
)

# ==========================================
# 7. KALIBRASI STEREO
# ==========================================

rms_stereo, K_left, D_left, K_right, D_right, R, T, E, F = (
    cv2.stereoCalibrate(
        objpoints,
        imgpoints_left,
        imgpoints_right,
        K_left,
        D_left,
        K_right,
        D_right,
        image_size,
        criteria=criteria,
        flags=cv2.CALIB_FIX_INTRINSIC
    )
)

baseline = np.linalg.norm(T)

# ==========================================
# 8. STEREO RECTIFICATION
# ==========================================

R1, R2, P1, P2, Q, roi1, roi2 = cv2.stereoRectify(
    K_left,
    D_left,
    K_right,
    D_right,
    image_size,
    R,
    T,
    flags=cv2.CALIB_ZERO_DISPARITY,
    alpha=0
)

# ==========================================
# 9. SIMPAN HASIL KALIBRASI
# ==========================================

np.savez(
    OUTPUT_FILE,
    K_left=K_left,
    D_left=D_left,
    K_right=K_right,
    D_right=D_right,
    R=R,
    T=T,
    E=E,
    F=F,
    R1=R1,
    R2=R2,
    P1=P1,
    P2=P2,
    Q=Q,
    roi1=roi1,
    roi2=roi2,
    baseline=baseline,
    image_size=image_size,
    rms_left=rms_left,
    rms_right=rms_right,
    rms_stereo=rms_stereo,
    square_size=SQUARE_SIZE,
    chessboard_size=CHESSBOARD_SIZE
)

# ==========================================
# 10. TAMPILKAN HASIL
# ==========================================

print("\n=== HASIL KALIBRASI ===")

print("Camera Matrix Left:")
print(K_left)

print("\nCamera Matrix Right:")
print(K_right)

print("\nRotation Matrix:")
print(R)

print("\nTranslation Vector:")
print(T)

print(f"\nRMS Left   : {rms_left:.4f} px")
print(f"RMS Right  : {rms_right:.4f} px")
print(f"RMS Stereo : {rms_stereo:.4f} px")

print(f"\nBaseline: {baseline:.2f} mm")
print(f"Baseline: {baseline / 10:.2f} cm")

print("\nFile tersimpan:", OUTPUT_FILE)
print("CALIBRATION SUCCESS")
