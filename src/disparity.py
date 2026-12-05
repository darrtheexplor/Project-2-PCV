
import cv2
import numpy as np


# ==========================================
# 1. CLASS STEREO DISPARITY
# ==========================================

class StereoDisparity:

    def __init__(
        self,
        num_disparities=128,
        block_size=5
    ):

        if num_disparities <= 0 or num_disparities % 16 != 0:
            raise ValueError(
                "num_disparities harus kelipatan 16."
            )

        if block_size < 3 or block_size % 2 == 0:
            raise ValueError(
                "block_size harus ganjil dan minimal 3."
            )

        self.num_disparities = num_disparities
        self.block_size = block_size

        # Stereo Semi-Global Block Matching

        self.stereo = cv2.StereoSGBM_create(

            minDisparity=0,

            numDisparities=num_disparities,

            blockSize=block_size,

            P1=8 * block_size ** 2,

            P2=32 * block_size ** 2,

            disp12MaxDiff=1,

            uniquenessRatio=10,

            speckleWindowSize=100,

            speckleRange=2,

            preFilterCap=31,

            mode=cv2.STEREO_SGBM_MODE_SGBM_3WAY
        )

    # ======================================
    # 2. MENGHITUNG DISPARITY
    # ======================================

    def compute_disparity(
        self, frame_left, frame_right
    ):

        if frame_left.shape != frame_right.shape:
            raise ValueError(
                "Ukuran frame kiri dan kanan berbeda."
            )

        gray_left = cv2.cvtColor(
            frame_left,
            cv2.COLOR_BGR2GRAY
        )

        gray_right = cv2.cvtColor(
            frame_right,
            cv2.COLOR_BGR2GRAY
        )

        disparity = self.stereo.compute(
            gray_left,
            gray_right
        )

        # OpenCV menggunakan fixed-point disparity
        # sehingga hasil harus dibagi 16

        disparity = disparity.astype(
            np.float32
        ) / 16.0

        return disparity

    # ======================================
    # 3. VISUALISASI DISPARITY MAP
    # ======================================

    def visualize_disparity(self, disparity):

        valid = (
            np.isfinite(disparity) &
            (disparity > 0)
        )

        normalized = np.zeros(
            disparity.shape,
            dtype=np.uint8
        )

        normalized[valid] = np.clip(
            disparity[valid] /
            self.num_disparities * 255,
            0,
            255
        ).astype(np.uint8)

        color_map = cv2.applyColorMap(
            normalized,
            cv2.COLORMAP_JET
        )

        # Piksel disparity tidak valid dibuat hitam

        color_map[~valid] = 0

        return color_map

    # ======================================
    # 4. MENGHITUNG DEPTH MAP
    # ======================================

    def compute_depth(
        self, disparity, focal_length, baseline
    ):

        if focal_length <= 0 or baseline <= 0:
            raise ValueError(
                "Focal length dan baseline harus positif."
            )

        depth = np.full(
            disparity.shape,
            np.nan,
            dtype=np.float32
        )

        valid = (
            np.isfinite(disparity) &
            (disparity > 0)
        )

        # Z = f * B / d
        # Baseline dalam mm
        # Hasil depth dalam mm

        depth[valid] = (
            focal_length * baseline
        ) / disparity[valid]

        return depth

    # ======================================
    # 5. REPROYEKSI MENJADI TITIK 3D
    # ======================================

    def compute_3d(self, disparity, Q):

        points_3d = cv2.reprojectImageTo3D(
            disparity,
            Q
        )

        invalid = (
            ~np.isfinite(disparity) |
            (disparity <= 0) |
            ~np.all(np.isfinite(points_3d), axis=2) |
            (points_3d[:, :, 2] <= 0)
        )

        points_3d[invalid] = np.nan

        return points_3d


# ==========================================
# 6. PENGUJIAN AWAL
# ==========================================

if __name__ == "__main__":

    print("=== STEREO DISPARITY ===")

    stereo = StereoDisparity()

    print("Stereo matching: SGBM")
    print("Num disparities:", stereo.num_disparities)
    print("Block size:", stereo.block_size)

    # Pengujian menggunakan data simulasi
    # Bukan parameter kamera asli

    disparity_test = np.array(
        [[40.0, 20.0, 0.0]],
        dtype=np.float32
    )

    focal_test = 800.0
    baseline_test = 60.0

    depth_test = stereo.compute_depth(
        disparity_test,
        focal_test,
        baseline_test
    )

    print("\n=== SIMULATION TEST ===")
    print("Disparity (px):", disparity_test)
    print("Depth (mm):", depth_test)
    print("Depth (cm):", depth_test / 10)

    assert np.allclose(
        depth_test[0, :2],
        [1200.0, 2400.0]
    )

    assert np.isnan(depth_test[0, 2])

    print("\nDISPARITY READY")
