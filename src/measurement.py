
import cv2
import numpy as np


# ==========================================
# 1. CLASS STEREO MEASUREMENT
# ==========================================

class StereoMeasurement:

    def __init__(self, radius=3):

        self.radius = radius

    # ======================================
    # 2. MENGAMBIL KOORDINAT TITIK 3D
    # ======================================

    def get_3d_point(self, points_3d, point):

        x, y = map(int, point)

        height, width = points_3d.shape[:2]

        if not (0 <= x < width and 0 <= y < height):
            return None

        center = points_3d[y, x]

        # Titik pusat harus memiliki depth valid

        if not np.all(np.isfinite(center)):
            return None

        if center[2] <= 0:
            return None

        x1 = max(0, x - self.radius)
        x2 = min(width, x + self.radius + 1)

        y1 = max(0, y - self.radius)
        y2 = min(height, y + self.radius + 1)

        region = points_3d[y1:y2, x1:x2]

        region = region.reshape(-1, 3)

        valid = (
            np.all(np.isfinite(region), axis=1) &
            (region[:, 2] > 0)
        )

        # Mengurangi pencampuran titik objek
        # dengan background yang berbeda kedalaman

        depth_tolerance = max(
            30.0,
            center[2] * 0.03
        )

        valid &= (
            np.abs(region[:, 2] - center[2])
            <= depth_tolerance
        )

        valid_points = region[valid]

        if len(valid_points) < 3:
            return None

        # Median untuk mengurangi noise depth

        median_depth = np.median(
            valid_points[:, 2]
        )

        # Mempertahankan arah titik pusat

        point_3d = center * (
            median_depth / center[2]
        )

        return point_3d

    # ======================================
    # 3. JARAK ANTARA DUA TITIK 3D
    # ======================================

    def distance_cm(self, point_a, point_b):

        if point_a is None or point_b is None:
            return None

        point_a = np.asarray(
            point_a,
            dtype=np.float64
        )

        point_b = np.asarray(
            point_b,
            dtype=np.float64
        )

        if not np.all(np.isfinite(point_a)):
            return None

        if not np.all(np.isfinite(point_b)):
            return None

        distance_mm = np.linalg.norm(
            point_a - point_b
        )

        return float(distance_mm / 10.0)

    # ======================================
    # 4. MENGUKUR JARAK DARI KAMERA
    # ======================================

    def depth_cm(self, points_3d, point):

        position = self.get_3d_point(
            points_3d,
            point
        )

        if position is None:
            return None

        return float(position[2] / 10.0)

    # ======================================
    # 5. MENGUKUR TINGGI SUBJEK
    # ======================================

    def measure_subject(
        self,
        points_3d,
        head_point,
        foot_point
    ):

        head_3d = self.get_3d_point(
            points_3d,
            head_point
        )

        foot_3d = self.get_3d_point(
            points_3d,
            foot_point
        )

        height_cm = self.distance_cm(
            head_3d,
            foot_3d
        )

        return height_cm

    # ======================================
    # 6. MENGUKUR DIMENSI OBJEK
    # ======================================

    def measure_object(
        self,
        points_3d,
        origin,
        length_point,
        width_point,
        height_point
    ):

        origin_3d = self.get_3d_point(
            points_3d,
            origin
        )

        length_3d = self.get_3d_point(
            points_3d,
            length_point
        )

        width_3d = self.get_3d_point(
            points_3d,
            width_point
        )

        height_3d = self.get_3d_point(
            points_3d,
            height_point
        )

        dimensions = {

            "length_cm": self.distance_cm(
                origin_3d,
                length_3d
            ),

            "width_cm": self.distance_cm(
                origin_3d,
                width_3d
            ),

            "height_cm": self.distance_cm(
                origin_3d,
                height_3d
            )
        }

        return dimensions

    # ======================================
    # 7. MENAMPILKAN HASIL PENGUKURAN
    # ======================================

    def draw_measurement(
        self,
        frame,
        point_a,
        point_b,
        value,
        label,
        color=(0, 255, 0)
    ):

        point_a = tuple(map(int, point_a))
        point_b = tuple(map(int, point_b))

        cv2.line(
            frame,
            point_a,
            point_b,
            color,
            2
        )

        cv2.circle(
            frame,
            point_a,
            5,
            color,
            -1
        )

        cv2.circle(
            frame,
            point_b,
            5,
            color,
            -1
        )

        center = (
            (point_a[0] + point_b[0]) // 2,
            (point_a[1] + point_b[1]) // 2
        )

        if value is None:

            text = f"{label}: N/A"

        else:

            text = f"{label}: {value:.2f} cm"

        text_position = (
            center[0] + 10,
            max(20, center[1] - 10)
        )

        cv2.putText(
            frame,
            text,
            text_position,
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 0, 0),
            4
        )

        cv2.putText(
            frame,
            text,
            text_position,
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            color,
            2
        )

        return frame

    # ======================================
    # 8. MENGHITUNG ERROR PENGUKURAN
    # ======================================

    def calculate_error(
        self,
        actual_cm,
        measured_cm
    ):

        if measured_cm is None:
            return None

        if actual_cm <= 0:
            return None

        if not np.isfinite(measured_cm):
            return None

        absolute_error = abs(
            measured_cm - actual_cm
        )

        percentage_error = (
            absolute_error / actual_cm
        ) * 100

        return {
            "absolute_error_cm": absolute_error,
            "percentage_error": percentage_error
        }


# ==========================================
# 9. PENGUJIAN AWAL
# ==========================================

if __name__ == "__main__":

    print("=== STEREO MEASUREMENT ===")

    measurement = StereoMeasurement()

    # Simulasi koordinat 3D dalam milimeter
    # Bukan hasil pengukuran kamera asli

    head = np.array(
        [0, 0, 2000],
        dtype=np.float32
    )

    foot = np.array(
        [0, 1600, 2000],
        dtype=np.float32
    )

    origin = np.array(
        [0, 0, 1500],
        dtype=np.float32
    )

    length_point = np.array(
        [300, 0, 1500],
        dtype=np.float32
    )

    width_point = np.array(
        [0, 0, 1700],
        dtype=np.float32
    )

    height_point = np.array(
        [0, 150, 1500],
        dtype=np.float32
    )

    subject_height = measurement.distance_cm(
        head,
        foot
    )

    object_length = measurement.distance_cm(
        origin,
        length_point
    )

    object_width = measurement.distance_cm(
        origin,
        width_point
    )

    object_height = measurement.distance_cm(
        origin,
        height_point
    )

    print("\n=== SIMULATION TEST ===")

    print(
        f"Subject height: {subject_height:.2f} cm"
    )

    print(
        f"Object length : {object_length:.2f} cm"
    )

    print(
        f"Object width  : {object_width:.2f} cm"
    )

    print(
        f"Object height : {object_height:.2f} cm"
    )

    error = measurement.calculate_error(
        actual_cm=162.0,
        measured_cm=subject_height
    )

    print("\n=== ERROR TEST ===")

    print("Actual height: 162.00 cm")

    print(
        f"Measured height: {subject_height:.2f} cm"
    )

    print(
        f"Absolute error: "
        f"{error['absolute_error_cm']:.2f} cm"
    )

    print(
        f"Percentage error: "
        f"{error['percentage_error']:.2f}%"
    )

    assert np.isclose(subject_height, 160.0)
    assert np.isclose(object_length, 30.0)
    assert np.isclose(object_width, 20.0)
    assert np.isclose(object_height, 15.0)

    print("\nMEASUREMENT READY")
