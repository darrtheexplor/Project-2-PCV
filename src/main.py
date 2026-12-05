
import cv2
import numpy as np
from pathlib import Path

from rectification import StereoRectification
from disparity import StereoDisparity
from measurement import StereoMeasurement


# ==========================================
# 1. KONFIGURASI
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

CALIBRATION_FILE = (
    BASE_DIR / "calibration" / "calibration_data.npz"
)

VIDEO_FILE = BASE_DIR / "videos" / "recording.mp4"

OUTPUT_VIDEO = BASE_DIR / "results" / "output_video.mp4"

RESULT_FILE = BASE_DIR / "results" / "measurements.csv"

EPIPOLAR_FILE = BASE_DIR / "results" / "rectification_result.jpg"

WINDOW_NAME = "Stereo Camera Measurement"

POINT_LABELS = [
    "Head",
    "Foot",
    "Object Origin",
    "Length End",
    "Width End",
    "Height End"
]


# ==========================================
# 2. MEMISAHKAN VIDEO STEREO
# ==========================================

def split_stereo_frame(frame):

    height, width = frame.shape[:2]

    if width % 2 != 0:
        raise ValueError(
            "Lebar frame stereo harus genap."
        )

    middle = width // 2

    frame_left = frame[:, :middle]
    frame_right = frame[:, middle:]

    return frame_left, frame_right


# ==========================================
# 3. PEMILIHAN TITIK REFERENSI
# ==========================================

def select_points(frame):

    selected_points = []

    def mouse_callback(event, x, y, flags, param):

        if event == cv2.EVENT_LBUTTONDOWN:

            if len(selected_points) < 6:

                selected_points.append((x, y))

                print(
                    POINT_LABELS[
                        len(selected_points) - 1
                    ],
                    ":",
                    (x, y)
                )

    window = "Select Measurement Points"

    cv2.namedWindow(window, cv2.WINDOW_AUTOSIZE)

    cv2.setMouseCallback(
        window,
        mouse_callback
    )

    while True:

        preview = frame.copy()

        for i, point in enumerate(selected_points):

            cv2.circle(
                preview,
                point,
                5,
                (0, 0, 255),
                -1
            )

            cv2.putText(
                preview,
                str(i + 1),
                (point[0] + 8, point[1] - 8),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

        if len(selected_points) < 6:

            instruction = (
                f"Click: "
                f"{POINT_LABELS[len(selected_points)]}"
            )

        else:

            instruction = (
                "ENTER: Continue | R: Reset"
            )

        cv2.putText(
            preview,
            instruction,
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 255),
            2
        )

        cv2.imshow(window, preview)

        key = cv2.waitKey(20) & 0xFF

        if key == ord("r"):

            selected_points.clear()

        elif key in (10, 13):

            if len(selected_points) == 6:

                cv2.destroyWindow(window)

                return np.array(
                    selected_points,
                    dtype=np.float32
                ).reshape(-1, 1, 2)

        elif key in (27, ord("q")):

            cv2.destroyWindow(window)

            return None


# ==========================================
# 4. PELACAKAN TITIK PADA VIDEO
# ==========================================

def track_points(previous_gray, current_gray, points):

    lk_params = dict(

        winSize=(21, 21),

        maxLevel=3,

        criteria=(
            cv2.TERM_CRITERIA_EPS |
            cv2.TERM_CRITERIA_COUNT,
            30,
            0.01
        )
    )

    new_points, status, error = (
        cv2.calcOpticalFlowPyrLK(
            previous_gray,
            current_gray,
            points,
            None,
            **lk_params
        )
    )

    if new_points is None or status is None:
        return None

    if not np.all(status == 1):
        return None

    if not np.all(np.isfinite(new_points)):
        return None

    # Forward-backward consistency check

    back_points, back_status, _ = (
        cv2.calcOpticalFlowPyrLK(
            current_gray,
            previous_gray,
            new_points,
            None,
            **lk_params
        )
    )

    if back_points is None or back_status is None:
        return None

    if not np.all(back_status == 1):
        return None

    fb_error = np.linalg.norm(
        points.reshape(-1, 2) -
        back_points.reshape(-1, 2),
        axis=1
    )

    if not np.all(np.isfinite(fb_error)):
        return None

    if np.any(fb_error > 1.5):
        return None

    height, width = current_gray.shape[:2]

    xy = new_points.reshape(-1, 2)

    if np.any(xy[:, 0] < 0):
        return None

    if np.any(xy[:, 0] >= width):
        return None

    if np.any(xy[:, 1] < 0):
        return None

    if np.any(xy[:, 1] >= height):
        return None

    return new_points


# ==========================================
# 5. FORMAT HASIL PENGUKURAN
# ==========================================

def format_value(value):

    if value is None:
        return "N/A"

    return f"{value:.2f} cm"


def draw_text(frame, text, position):

    cv2.putText(
        frame,
        text,
        position,
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (0, 0, 0),
        4
    )

    cv2.putText(
        frame,
        text,
        position,
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (255, 255, 255),
        1
    )


# ==========================================
# 6. PROGRAM UTAMA
# ==========================================

def main():

    print("=== STEREO CAMERA MEASUREMENT ===")

    # Pemeriksaan file kalibrasi

    if (
        not CALIBRATION_FILE.exists()
        or CALIBRATION_FILE.stat().st_size == 0
    ):

        print("File kalibrasi belum tersedia.")
        print("Jalankan calibration.py terlebih dahulu.")
        print("MAIN PROGRAM INITIAL CHECK PASSED")

        return

    # Pemeriksaan video

    if not VIDEO_FILE.exists():

        print("Video recording.mp4 belum tersedia.")
        print("MAIN PROGRAM INITIAL CHECK PASSED")

        return

    try:

        rectifier = StereoRectification(
            CALIBRATION_FILE
        )

    except (OSError, ValueError, KeyError, EOFError) as e:

        print("Data kalibrasi belum valid:", e)

        return

    stereo = StereoDisparity(
        num_disparities=128,
        block_size=5
    )

    measurement = StereoMeasurement()

    focal_length = float(rectifier.P1[0, 0])

    baseline = rectifier.baseline

    print("Focal length:", focal_length, "px")
    print("Baseline:", baseline, "mm")

    # ======================================
    # 7. MEMBACA VIDEO
    # ======================================

    cap = cv2.VideoCapture(str(VIDEO_FILE))

    if not cap.isOpened():

        print("Video tidak dapat dibuka.")

        cap.release()

        return

    fps = cap.get(cv2.CAP_PROP_FPS)

    if not np.isfinite(fps) or fps <= 0:
        fps = 30.0

    print("Video FPS:", fps)

    writer = None

    previous_gray = None

    tracked_points = None

    frame_number = 0

    results = []

    try:

        while True:

            ret, frame = cap.read()

            if not ret:
                break

            frame_number += 1

            # ==============================
            # 8. SPLIT DAN RECTIFICATION
            # ==============================

            frame_left, frame_right = (
                split_stereo_frame(frame)
            )

            rect_left, rect_right = (
                rectifier.rectify(
                    frame_left,
                    frame_right
                )
            )

            current_gray = cv2.cvtColor(
                rect_left,
                cv2.COLOR_BGR2GRAY
            )

            # Simpan visualisasi rectification

            if frame_number == 1:

                epipolar = (
                    rectifier.draw_epipolar_lines(
                        rect_left,
                        rect_right
                    )
                )

                cv2.imwrite(
                    str(EPIPOLAR_FILE),
                    epipolar
                )

            # ==============================
            # 9. DISPARITY DAN DEPTH
            # ==============================

            disparity = stereo.compute_disparity(
                rect_left,
                rect_right
            )

            disparity_color = (
                stereo.visualize_disparity(
                    disparity
                )
            )

            depth = stereo.compute_depth(
                disparity,
                focal_length,
                baseline
            )

            points_3d = stereo.compute_3d(
                disparity,
                rectifier.Q
            )

            # ==============================
            # 10. PILIH / LACAK TITIK
            # ==============================

            if (
                tracked_points is not None
                and previous_gray is not None
            ):

                tracked_points = track_points(
                    previous_gray,
                    current_gray,
                    tracked_points
                )

                if tracked_points is None:

                    print(
                        "Tracking lost. "
                        "Select points again."
                    )

            if tracked_points is None:

                tracked_points = select_points(
                    rect_left
                )

                if tracked_points is None:
                    break

            points = np.rint(
                tracked_points.reshape(-1, 2)
            ).astype(int)

            (
                head,
                foot,
                origin,
                length_end,
                width_end,
                height_end
            ) = [tuple(p) for p in points]

            # ==============================
            # 11. PENGUKURAN SUBJEK
            # ==============================

            subject_height = (
                measurement.measure_subject(
                    points_3d,
                    head,
                    foot
                )
            )

            # Jarak subjek menggunakan median
            # kedalaman titik kepala dan kaki

            subject_depths = [

                measurement.depth_cm(
                    points_3d,
                    head
                ),

                measurement.depth_cm(
                    points_3d,
                    foot
                )
            ]

            valid_depths = [
                value for value in subject_depths
                if value is not None
            ]

            subject_distance = (

                float(np.median(valid_depths))

                if valid_depths

                else None
            )

            # ==============================
            # 12. PENGUKURAN OBJEK
            # ==============================

            dimensions = (
                measurement.measure_object(
                    points_3d,
                    origin,
                    length_end,
                    width_end,
                    height_end
                )
            )

            object_distance = (
                measurement.depth_cm(
                    points_3d,
                    origin
                )
            )

            # ==============================
            # 13. VISUALISASI PENGUKURAN
            # ==============================

            display = rect_left.copy()

            measurement.draw_measurement(
                display,
                head,
                foot,
                subject_height,
                "Height",
                (0, 255, 0)
            )

            measurement.draw_measurement(
                display,
                origin,
                length_end,
                dimensions["length_cm"],
                "Length",
                (255, 150, 0)
            )

            measurement.draw_measurement(
                display,
                origin,
                width_end,
                dimensions["width_cm"],
                "Width",
                (0, 165, 255)
            )

            measurement.draw_measurement(
                display,
                origin,
                height_end,
                dimensions["height_cm"],
                "Obj Height",
                (255, 0, 255)
            )

            draw_text(
                display,
                "Subject Z: " +
                format_value(subject_distance),
                (10, 25)
            )

            draw_text(
                display,
                "Object Z: " +
                format_value(object_distance),
                (10, 50)
            )

            draw_text(
                display,
                f"Frame: {frame_number}",
                (10, 75)
            )

            draw_text(
                disparity_color,
                "Disparity Map",
                (10, 25)
            )

            combined = np.hstack(
                (display, disparity_color)
            )

            # ==============================
            # 14. MENYIMPAN OUTPUT VIDEO
            # ==============================

            if writer is None:

                height, width = combined.shape[:2]

                fourcc = cv2.VideoWriter_fourcc(
                    *"mp4v"
                )

                writer = cv2.VideoWriter(
                    str(OUTPUT_VIDEO),
                    fourcc,
                    fps,
                    (width, height)
                )

                if not writer.isOpened():

                    raise RuntimeError(
                        "Output video tidak dapat dibuat."
                    )

            writer.write(combined)

            # ==============================
            # 15. MENYIMPAN DATA PENGUKURAN
            # ==============================

            values = [

                frame_number,

                (frame_number - 1) / fps,

                subject_height,

                subject_distance,

                dimensions["length_cm"],

                dimensions["width_cm"],

                dimensions["height_cm"],

                object_distance
            ]

            results.append([

                np.nan if value is None else value

                for value in values

            ])

            previous_gray = current_gray.copy()

            # ==============================
            # 16. MENAMPILKAN VIDEO
            # ==============================

            preview = combined

            scale = min(
                1.0,
                1400 / combined.shape[1]
            )

            if scale < 1.0:

                preview = cv2.resize(
                    combined,
                    None,
                    fx=scale,
                    fy=scale
                )

            cv2.imshow(
                WINDOW_NAME,
                preview
            )

            key = cv2.waitKey(
                max(1, int(1000 / fps))
            ) & 0xFF

            # Q atau ESC untuk berhenti

            if key in (ord("q"), 27):
                break

            # R untuk memilih ulang titik

            if key == ord("r"):
                tracked_points = None

    finally:

        cap.release()

        if writer is not None:
            writer.release()

        cv2.destroyAllWindows()

        # ==================================
        # 17. EXPORT CSV
        # ==================================

        if results:

            header = (
                "frame,time_seconds,"
                "subject_height_cm,"
                "subject_distance_cm,"
                "object_length_cm,"
                "object_width_cm,"
                "object_height_cm,"
                "object_distance_cm"
            )

            np.savetxt(
                RESULT_FILE,
                np.asarray(results),
                delimiter=",",
                header=header,
                comments="",
                fmt="%.4f"
            )

            print("\n=== OUTPUT FILES ===")

            print("Video:", OUTPUT_VIDEO)

            print("Measurement CSV:", RESULT_FILE)

            print("Rectification:", EPIPOLAR_FILE)

            print(
                "Processed frames:",
                len(results)
            )

            print("OUTPUT SAVED")

        else:

            print("Belum ada frame yang diproses.")


# ==========================================
# 18. MENJALANKAN PROGRAM
# ==========================================

if __name__ == "__main__":

    main()
