
import cv2
import numpy as np
from pathlib import Path

from rectification import StereoRectification


# ==========================================
# 1. KONFIGURASI
# ==========================================

CHESSBOARD_SIZE = (9, 6)

BASE_DIR = Path(__file__).resolve().parent.parent

CALIBRATION_DIR = BASE_DIR / "calibration"

CALIBRATION_FILE = (
    CALIBRATION_DIR / "calibration_data.npz"
)

LEFT_DIR = CALIBRATION_DIR / "left"
RIGHT_DIR = CALIBRATION_DIR / "right"

OUTPUT_IMAGE = BASE_DIR / "results" / "rectification_comparison.jpg"

OUTPUT_CSV = BASE_DIR / "results" / "rectification_evaluation.csv"

criteria = (
    cv2.TERM_CRITERIA_EPS |
    cv2.TERM_CRITERIA_MAX_ITER,
    100,
    0.001
)


# ==========================================
# 2. DETEKSI TITIK CHESSBOARD
# ==========================================

def detect_corners(frame):

    gray = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2GRAY
    )

    found, corners = cv2.findChessboardCorners(
        gray,
        CHESSBOARD_SIZE,
        None
    )

    if not found:
        return None

    corners = cv2.cornerSubPix(
        gray,
        corners,
        (11, 11),
        (-1, -1),
        criteria
    )

    return corners


# ==========================================
# 3. VERTICAL DISPARITY ERROR
# ==========================================

def vertical_error(corners_left, corners_right):

    left = corners_left.reshape(-1, 2)
    right = corners_right.reshape(-1, 2)

    if left.shape != right.shape:
        raise ValueError(
            "Jumlah titik kiri dan kanan berbeda."
        )

    return np.abs(
        left[:, 1] - right[:, 1]
    )


# ==========================================
# 4. VISUALISASI TITIK BERPASANGAN
# ==========================================

def draw_correspondences(
    frame_left,
    frame_right,
    corners_left,
    corners_right,
    title
):

    combined = np.hstack(
        (frame_left.copy(), frame_right.copy())
    )

    width_left = frame_left.shape[1]

    left = corners_left.reshape(-1, 2)
    right = corners_right.reshape(-1, 2)

    # Menampilkan beberapa titik agar
    # visualisasi tidak terlalu ramai

    for i in range(0, len(left), 6):

        x1, y1 = np.rint(left[i]).astype(int)
        x2, y2 = np.rint(right[i]).astype(int)

        point_left = (int(x1), int(y1))

        point_right = (
            int(x2 + width_left),
            int(y2)
        )

        cv2.circle(
            combined,
            point_left,
            4,
            (0, 0, 255),
            -1
        )

        cv2.circle(
            combined,
            point_right,
            4,
            (0, 0, 255),
            -1
        )

        cv2.line(
            combined,
            point_left,
            point_right,
            (0, 255, 0),
            1
        )

    cv2.putText(
        combined,
        title,
        (10, 25),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (0, 255, 255),
        2
    )

    return combined


# ==========================================
# 5. SIMULATION TEST
# ==========================================

def simulation_test():

    print("\n=== SIMULATION TEST ===")

    # Data simulasi, bukan hasil kamera asli

    left = np.array([
        [[100, 100]],
        [[200, 200]],
        [[300, 300]]
    ], dtype=np.float32)

    right_before = np.array([
        [[80, 104]],
        [[180, 206]],
        [[280, 308]]
    ], dtype=np.float32)

    right_after = np.array([
        [[80, 100.5]],
        [[180, 200.2]],
        [[280, 300.3]]
    ], dtype=np.float32)

    error_before = np.mean(
        vertical_error(left, right_before)
    )

    error_after = np.mean(
        vertical_error(left, right_after)
    )

    print(
        f"Error before: {error_before:.4f} px"
    )

    print(
        f"Error after : {error_after:.4f} px"
    )

    assert np.isclose(
        error_before, 6.0
    )

    assert np.isclose(
        error_after,
        1.0 / 3.0,
        atol=0.0001
    )

    print("\nRECTIFICATION VERIFICATION READY")


# ==========================================
# 6. PROGRAM UTAMA
# ==========================================

def main():

    print("=== RECTIFICATION VERIFICATION ===")

    if (
        not CALIBRATION_FILE.exists()
        or CALIBRATION_FILE.stat().st_size == 0
    ):

        print("File kalibrasi belum tersedia.")

        simulation_test()

        return

    try:

        rectifier = StereoRectification(
            CALIBRATION_FILE
        )

    except (OSError, ValueError, KeyError, EOFError) as e:

        print("Data kalibrasi belum valid:", e)

        return

    extensions = {
        ".png", ".jpg", ".jpeg", ".bmp"
    }

    left_images = {
        p.stem: p
        for p in LEFT_DIR.iterdir()
        if p.suffix.lower() in extensions
    }

    right_images = {
        p.stem: p
        for p in RIGHT_DIR.iterdir()
        if p.suffix.lower() in extensions
    }

    pairs = sorted(
        left_images.keys() &
        right_images.keys()
    )

    print("Image pairs:", len(pairs))

    results = []

    all_before = []
    all_after = []

    comparison = None

    # ======================================
    # 7. VERIFIKASI SETIAP PASANGAN GAMBAR
    # ======================================

    for name in pairs:

        left = cv2.imread(
            str(left_images[name])
        )

        right = cv2.imread(
            str(right_images[name])
        )

        if left is None or right is None:
            continue

        if (
            left.shape[:2][::-1]
            != rectifier.image_size
            or right.shape[:2][::-1]
            != rectifier.image_size
        ):

            print(f"[SKIP] {name}: resolution")

            continue

        corners_left = detect_corners(left)

        corners_right = detect_corners(right)

        if (
            corners_left is None
            or corners_right is None
        ):

            print(f"[SKIP] {name}: chessboard")

            continue

        # Rectification frame

        rect_left, rect_right = (
            rectifier.rectify(left, right)
        )

        # Transformasi titik chessboard
        # menggunakan parameter rectification

        rect_corners_left = cv2.undistortPoints(
            corners_left,
            rectifier.K_left,
            rectifier.D_left,
            R=rectifier.R1,
            P=rectifier.P1
        )

        rect_corners_right = cv2.undistortPoints(
            corners_right,
            rectifier.K_right,
            rectifier.D_right,
            R=rectifier.R2,
            P=rectifier.P2
        )

        before = vertical_error(
            corners_left,
            corners_right
        )

        after = vertical_error(
            rect_corners_left,
            rect_corners_right
        )

        mean_before = float(np.mean(before))
        mean_after = float(np.mean(after))

        max_after = float(np.max(after))

        all_before.extend(before.tolist())
        all_after.extend(after.tolist())

        results.append([
            name,
            f"{mean_before:.4f}",
            f"{mean_after:.4f}",
            f"{max_after:.4f}",
            len(after)
        ])

        print(
            f"{name}: "
            f"{mean_before:.4f} px -> "
            f"{mean_after:.4f} px"
        )

        # Simpan contoh pasangan pertama

        if comparison is None:

            image_before = draw_correspondences(
                left,
                right,
                corners_left,
                corners_right,
                f"BEFORE: {mean_before:.3f} px"
            )

            image_after = draw_correspondences(
                rect_left,
                rect_right,
                rect_corners_left,
                rect_corners_right,
                f"AFTER: {mean_after:.3f} px"
            )

            comparison = np.vstack(
                (image_before, image_after)
            )

    # ======================================
    # 8. HASIL VERIFIKASI
    # ======================================

    if not results:

        print("Tidak ada pasangan yang valid.")

        return

    mean_before = np.mean(all_before)
    mean_after = np.mean(all_after)

    print("\n=== VERIFICATION RESULTS ===")

    print("Valid pairs:", len(results))

    print("Total corners:", len(all_after))

    print(
        f"Mean error before: "
        f"{mean_before:.4f} px"
    )

    print(
        f"Mean error after : "
        f"{mean_after:.4f} px"
    )

    print(
        f"Max error after  : "
        f"{np.max(all_after):.4f} px"
    )

    if mean_before > 0:

        improvement = (
            (mean_before - mean_after)
            / mean_before
        ) * 100

        print(
            f"Error reduction  : "
            f"{improvement:.2f}%"
        )

    # ======================================
    # 9. SIMPAN HASIL CSV
    # ======================================

    header = (
        "pair,"
        "mean_error_before_px,"
        "mean_error_after_px,"
        "max_error_after_px,"
        "corner_count"
    )

    np.savetxt(
        OUTPUT_CSV,
        np.asarray(results, dtype=str),
        delimiter=",",
        header=header,
        comments="",
        fmt="%s"
    )

    # ======================================
    # 10. SIMPAN VISUALISASI
    # ======================================

    if comparison is not None:

        saved = cv2.imwrite(
            str(OUTPUT_IMAGE),
            comparison
        )

        if saved:

            scale = min(
                1.0,
                1200 / comparison.shape[1],
                800 / comparison.shape[0]
            )

            preview = cv2.resize(
                comparison,
                None,
                fx=scale,
                fy=scale
            )

            cv2.imshow(
                "Rectification Comparison",
                preview
            )

            cv2.waitKey(0)

            cv2.destroyAllWindows()

            print("Image:", OUTPUT_IMAGE)

        else:

            print("Gagal menyimpan visualisasi.")

    print("CSV:", OUTPUT_CSV)

    print("VERIFICATION FINISHED")


if __name__ == "__main__":

    main()
