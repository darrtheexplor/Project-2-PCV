import cv2
import numpy as np
from pathlib import Path

from rectification import StereoRectification, CALIBRATION_FILE
from disparity import StereoDisparity

BASE = Path(__file__).resolve().parent.parent
VIDEO = BASE / "videos" / "recording.mp4"
RESULTS = BASE / "results"

RETRY_FRAMES = 30

LABELS = [
    "Puncak kepala",
    "Bagian bawah kaki",
    "Tepi kiri papan",
    "Tepi kanan papan",
    "Tepi atas papan",
    "Tepi bawah papan"
]


def draw_text(image, text, pos):
    for color, thick in [
        ((0, 0, 0), 3),
        ((255, 255, 255), 1)
    ]:
        cv2.putText(
            image, text, pos,
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55, color, thick
        )


def select_points(frame):
    points = []
    window = "Select Points"

    cv2.namedWindow(window)

    def click(event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN and len(points) < 6:
            points.append((x, y))

    cv2.setMouseCallback(window, click)

    while True:
        preview = frame.copy()

        for i, p in enumerate(points):
            cv2.circle(preview, p, 4, (0, 0, 255), -1)

            draw_text(
                preview, str(i + 1),
                (p[0] + 5, p[1] - 5)
            )

        text = (
            "Click: " + LABELS[len(points)]
            if len(points) < 6
            else "ENTER: Start | R: Reset"
        )

        draw_text(preview, text, (10, 25))
        draw_text(preview, "N / Q: Skip frame selection", (10, 50))

        cv2.imshow(window, preview)
        key = cv2.waitKey(20) & 255

        if key == ord("r"):
            points.clear()

        elif key in (10, 13) and len(points) == 6:
            cv2.destroyWindow(window)
            return np.array(points, dtype=np.float32)

        elif key in (ord("n"), ord("q")):
            cv2.destroyWindow(window)
            return None

        elif key == 27:
            cv2.destroyWindow(window)
            return None

        elif cv2.getWindowProperty(
            window, cv2.WND_PROP_VISIBLE
        ) < 1:
            return None


def track_points(prev, gray, points, valid):
    ids = np.flatnonzero(valid)
    updated = points.copy()
    good = np.zeros(6, dtype=bool)

    if len(ids) == 0:
        return updated, good

    old = points[ids].reshape(-1, 1, 2)

    params = dict(
        winSize=(31, 31),
        maxLevel=3,
        criteria=(
            cv2.TERM_CRITERIA_EPS |
            cv2.TERM_CRITERIA_COUNT,
            30, 0.01
        )
    )

    new, status, _ = cv2.calcOpticalFlowPyrLK(
        prev, gray, old, None, **params
    )

    if new is None or status is None:
        return updated, good

    candidates = np.flatnonzero(
        status.ravel().astype(bool) &
        np.isfinite(new).all(axis=(1, 2))
    )

    if len(candidates) == 0:
        return updated, good

    back, back_status, _ = cv2.calcOpticalFlowPyrLK(
        gray, prev, new[candidates], None, **params
    )

    if back is None or back_status is None:
        return updated, good

    error = np.linalg.norm(
        old[candidates].reshape(-1, 2) -
        back.reshape(-1, 2),
        axis=1
    )

    h, w = gray.shape

    for k, j in enumerate(candidates):
        x, y = new[j, 0]

        if (
            back_status[k, 0]
            and np.isfinite(error[k])
            and error[k] <= 2.0
            and 0 <= x < w
            and 0 <= y < h
        ):
            updated[ids[j]] = (x, y)
            good[ids[j]] = True

    return updated, good


def point_3d(disparity, Q, point, toward):
    point = np.asarray(point, dtype=float)

    direction = (
        np.asarray(toward, dtype=float) - point
    )

    length = np.linalg.norm(direction)

    if length < 1:
        return None

    direction /= length
    h, w = disparity.shape

    # Ambil disparity sedikit ke dalam objek
    for offset in (4, 7, 10):

        sample = point + direction * min(
            offset, length * 0.15
        )

        x, y = np.rint(sample).astype(int)

        if not (0 <= x < w and 0 <= y < h):
            continue

        patch = disparity[
            max(0, y - 2):min(h, y + 3),
            max(0, x - 2):min(w, x + 3)
        ]

        values = patch[
            np.isfinite(patch) & (patch > 0)
        ]

        if len(values) < 10:
            continue

        median = np.median(values)
        tolerance = max(0.75, median * 0.10)

        consistent = values[
            np.abs(values - median) <= tolerance
        ]

        if len(consistent) < 0.7 * len(values):
            continue

        d = float(np.median(consistent))

        # Rekonstruksi koordinat 3D
        result = Q @ np.array([
            point[0],
            point[1],
            d,
            1.0
        ])

        if abs(result[3]) < 1e-9:
            continue

        xyz = result[:3] / result[3]

        if np.isfinite(xyz).all() and xyz[2] > 0:
            return xyz

    return None


def distance_cm(a, b):
    if a is None or b is None:
        return None

    return float(np.linalg.norm(a - b) / 10)


def median_depth(points_3d):
    values = [
        p[2] / 10
        for p in points_3d
        if p is not None
    ]

    return float(np.median(values)) if values else None


def fmt(value):
    if value is None or not np.isfinite(value):
        return "N/A"

    return f"{value:.2f} cm"


def draw_measurement(image, a, b, value, color):
    a = tuple(np.rint(a).astype(int))
    b = tuple(np.rint(b).astype(int))

    cv2.line(image, a, b, color, 2)
    cv2.circle(image, a, 4, color, -1)
    cv2.circle(image, b, 4, color, -1)

    center = (
        (a[0] + b[0]) // 2,
        (a[1] + b[1]) // 2
    )

    draw_text(image, fmt(value), center)


def main():
    print("=== STEREO CAMERA MEASUREMENT ===")
    print("Object: Clipboard")
    print("Mode: Full Video Processing")

    if not CALIBRATION_FILE.exists() or not CALIBRATION_FILE.stat().st_size:
        print("Data kalibrasi belum tersedia.")
        return

    if not VIDEO.exists() or not VIDEO.stat().st_size:
        print("Video belum tersedia.")
        return

    RESULTS.mkdir(exist_ok=True)

    rect = StereoRectification()
    stereo = StereoDisparity()

    cap = cv2.VideoCapture(str(VIDEO))

    writer = None
    prev = None
    rows = []

    points = np.zeros((6, 2), dtype=np.float32)
    valid = np.zeros(6, dtype=bool)

    frame_no = 0
    next_select = 1
    total = 0
    stopped = False
    fps = 30

    try:
        if not cap.isOpened():
            print("Video gagal dibuka.")
            return

        fps = cap.get(cv2.CAP_PROP_FPS)

        if not np.isfinite(fps) or fps <= 0:
            fps = 30

        total = int(
            cap.get(cv2.CAP_PROP_FRAME_COUNT)
        )

        print("Total video frames:", total)
        print("FPS:", fps)
        print("Durasi video:", round(total / fps, 2), "detik")
        print("R: Pilih ulang titik")
        print("N / Q: Lewati pemilihan titik")
        print("ESC pada video utama: Hentikan program")

        while True:
            ok, frame = cap.read()

            # Berhenti ketika video selesai
            if not ok:
                break

            frame_no += 1

            if frame.shape[1] % 2:
                raise ValueError(
                    "Lebar video stereo tidak valid."
                )

            # Pisahkan kamera kiri dan kanan
            left, right = np.hsplit(frame, 2)

            # Stereo rectification
            left, right = rect.rectify(left, right)

            gray = cv2.cvtColor(
                left, cv2.COLOR_BGR2GRAY
            )

            # Hitung disparity
            disparity = stereo.compute_disparity(
                left, right
            )

            # Tracking titik secara independen
            if prev is not None and valid.any():
                points, valid = track_points(
                    prev, gray, points, valid
                )

            # Pemilihan ulang tidak menghentikan video
            if not valid.all() and frame_no >= next_select:

                selected = select_points(left)

                if selected is not None:
                    points = selected
                    valid[:] = True

                next_select = frame_no + RETRY_FRAMES

            pairs = [
                (0, 1),
                (2, 3),
                (4, 5)
            ]

            xyz = [None] * 6

            for a, b in pairs:

                if valid[a] and valid[b]:

                    xyz[a] = point_3d(
                        disparity,
                        rect.Q,
                        points[a],
                        points[b]
                    )

                    xyz[b] = point_3d(
                        disparity,
                        rect.Q,
                        points[b],
                        points[a]
                    )

            # Pengukuran tinggi badan
            subject_height = distance_cm(
                xyz[0], xyz[1]
            )

            # Pengukuran lebar papan
            board_width = distance_cm(
                xyz[2], xyz[3]
            )

            # Pengukuran tinggi papan
            board_height = distance_cm(
                xyz[4], xyz[5]
            )

            # Kedalaman subjek dan objek
            subject_z = median_depth(xyz[:2])
            board_z = median_depth(xyz[2:])

            display = left.copy()

            measures = [
                (0, 1, subject_height, (0, 255, 0)),
                (2, 3, board_width, (0, 165, 255)),
                (4, 5, board_height, (255, 255, 0))
            ]

            for a, b, value, color in measures:

                if valid[a] and valid[b]:

                    draw_measurement(
                        display,
                        points[a],
                        points[b],
                        value,
                        color
                    )

            progress = (
                frame_no / total * 100
                if total > 0 else 0
            )

            texts = [
                "Body Height: " + fmt(subject_height),
                "Board Width: " + fmt(board_width),
                "Board Height: " + fmt(board_height),
                "Subject Z: " + fmt(subject_z),
                "Board Z: " + fmt(board_z),
                f"Frame: {frame_no}/{total}",
                f"Tracking: {valid.sum()}/6",
                f"Progress: {progress:.1f}%"
            ]

            for i, text in enumerate(texts):
                draw_text(
                    display, text,
                    (10, 25 + i * 25)
                )

            # Membuat file video output
            if writer is None:

                writer = cv2.VideoWriter(
                    str(RESULTS / "output_video.mp4"),
                    cv2.VideoWriter_fourcc(*"mp4v"),
                    fps,
                    display.shape[1::-1]
                )

                if not writer.isOpened():
                    raise RuntimeError(
                        "Gagal membuat video output."
                    )

                cv2.imwrite(
                    str(RESULTS / "rectification_result.jpg"),
                    rect.draw_epipolar_lines(left, right)
                )

            # Semua frame tetap disimpan,
            # termasuk frame dengan pengukuran N/A
            writer.write(display)

            # Simpan data pengukuran
            values = [
                frame_no,
                (frame_no - 1) / fps,
                subject_height,
                board_height,
                board_width,
                subject_z,
                board_z
            ]

            rows.append([
                np.nan if v is None else v
                for v in values
            ])

            prev = gray

            cv2.imshow(
                "Stereo Measurement",
                display
            )

            key = cv2.waitKey(1) & 255

            # Q tidak menghentikan pemrosesan
            if key == ord("q"):
                print("Video masih diproses.")

            # Pilih ulang titik secara manual
            elif key == ord("r"):
                valid[:] = False
                next_select = frame_no + 1

            # Berhenti hanya jika benar-benar diperlukan
            elif key == 27:
                stopped = True
                break

            # Progres pada terminal
            if frame_no % 30 == 0:
                print(
                    f"Processing: {frame_no}/{total} "
                    f"({progress:.1f}%)"
                )

    finally:
        cap.release()

        if writer is not None:
            writer.release()

        cv2.destroyAllWindows()

        if rows:

            data = np.array(rows, dtype=float)

            np.savetxt(
                RESULTS / "measurements.csv",
                data,
                delimiter=",",
                header=(
                    "frame,time_seconds,"
                    "subject_height_cm,"
                    "object_height_cm,"
                    "object_width_cm,"
                    "subject_distance_cm,"
                    "object_distance_cm"
                ),
                comments="",
                fmt="%.4f"
            )

            print("\n=== MEASUREMENT FINISHED ===")

            print("Total original frames:", total)
            print("Total processed frames:", len(rows))

            print(
                "Valid body height:",
                np.isfinite(data[:, 2]).sum()
            )

            print(
                "Valid board width:",
                np.isfinite(data[:, 4]).sum()
            )

            print(
                "Valid board height:",
                np.isfinite(data[:, 3]).sum()
            )

            print(
                "Output duration:",
                round(len(rows) / fps, 2),
                "seconds"
            )

            if stopped:
                print("Video dihentikan secara manual.")

            elif total > 0 and len(rows) == total:
                print("FULL VIDEO PROCESSING SUCCESS")

            elif total > 0:
                print("PERINGATAN: Tidak semua frame diproses.")

            print("Hasil tersimpan di folder results.")

        else:
            print("Belum ada pengukuran tersimpan.")


if __name__ == "__main__":
    main()