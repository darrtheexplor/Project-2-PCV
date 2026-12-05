
import cv2
import numpy as np
from pathlib import Path

# ==========================================
# 1. KONFIGURASI PATH
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

CALIBRATION_FILE = (
    BASE_DIR / "calibration" / "calibration_data.npz"
)

# ==========================================
# 2. CLASS STEREO RECTIFICATION
# ==========================================

class StereoRectification:

    def __init__(self, calibration_file=CALIBRATION_FILE):

        if not calibration_file.exists():
            raise FileNotFoundError(
                "File kalibrasi belum tersedia."
            )

        with np.load(calibration_file) as data:

            self.K_left = data["K_left"]
            self.D_left = data["D_left"]

            self.K_right = data["K_right"]
            self.D_right = data["D_right"]

            self.R1 = data["R1"]
            self.R2 = data["R2"]

            self.P1 = data["P1"]
            self.P2 = data["P2"]

            self.Q = data["Q"]

            self.baseline = float(data["baseline"])

            self.image_size = tuple(
                map(int, data["image_size"])
            )

        # ==================================
        # 3. MEMBUAT RECTIFICATION MAP
        # ==================================

        self.map_left_x, self.map_left_y = (
            cv2.initUndistortRectifyMap(
                self.K_left,
                self.D_left,
                self.R1,
                self.P1,
                self.image_size,
                cv2.CV_32FC1
            )
        )

        self.map_right_x, self.map_right_y = (
            cv2.initUndistortRectifyMap(
                self.K_right,
                self.D_right,
                self.R2,
                self.P2,
                self.image_size,
                cv2.CV_32FC1
            )
        )

        print("Rectification maps berhasil dibuat.")

    # ======================================
    # 4. RECTIFICATION FRAME
    # ======================================

    def rectify(self, frame_left, frame_right):

        if frame_left.shape[:2][::-1] != self.image_size:
            raise ValueError(
                "Resolusi frame kiri berbeda dari kalibrasi."
            )

        if frame_right.shape[:2][::-1] != self.image_size:
            raise ValueError(
                "Resolusi frame kanan berbeda dari kalibrasi."
            )

        rectified_left = cv2.remap(
            frame_left,
            self.map_left_x,
            self.map_left_y,
            cv2.INTER_LINEAR
        )

        rectified_right = cv2.remap(
            frame_right,
            self.map_right_x,
            self.map_right_y,
            cv2.INTER_LINEAR
        )

        return rectified_left, rectified_right

    # ======================================
    # 5. GARIS EPIPOLAR HORIZONTAL
    # ======================================

    def draw_epipolar_lines(
        self, frame_left, frame_right, spacing=40
    ):

        combined = np.hstack(
            (frame_left, frame_right)
        )

        height, width = combined.shape[:2]

        for y in range(0, height, spacing):

            cv2.line(
                combined,
                (0, y),
                (width - 1, y),
                (0, 255, 0),
                1
            )

        cv2.putText(
            combined,
            "LEFT",
            (20, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        cv2.putText(
            combined,
            "RIGHT",
            (frame_left.shape[1] + 20, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        return combined


# ==========================================
# 6. PENGUJIAN AWAL
# ==========================================

if __name__ == "__main__":

    print("=== STEREO RECTIFICATION ===")

    if (
        not CALIBRATION_FILE.exists()
        or CALIBRATION_FILE.stat().st_size == 0
    ):

        print("File kalibrasi belum tersedia.")
        print("Jalankan calibration.py terlebih dahulu")
        print("setelah data chessboard tersedia.")

    else:

        try:

            rectifier = StereoRectification()

            print("Image size:", rectifier.image_size)

            print(
                "Baseline:",
                rectifier.baseline,
                "mm"
            )

            print("RECTIFICATION READY")

        except (OSError, ValueError, KeyError, EOFError) as e:

            print("Data kalibrasi belum valid.")
            print("Keterangan:", e)
