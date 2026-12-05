
import cv2
import numpy as np
from pathlib import Path
import time


# ==========================================
# 1. KONFIGURASI
# ==========================================

CAMERA_INDEX = 0

FRAME_WIDTH = 1280
FRAME_HEIGHT = 480

FPS = 30

BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_FILE = BASE_DIR / "videos" / "recording.mp4"

WINDOW_NAME = "Stereo Video Recorder"


# ==========================================
# 2. PROGRAM UTAMA
# ==========================================

def main():

    print("=== STEREO VIDEO RECORDER ===")

    print("Camera index:", CAMERA_INDEX)

    print(
        "Requested resolution:",
        FRAME_WIDTH,
        "x",
        FRAME_HEIGHT
    )

    print("Requested FPS:", FPS)

    confirm = input(
        "\nApakah kamera stereo lab sudah terhubung? (y/n): "
    )

    if confirm.lower() != "y":

        print("Kamera stereo belum digunakan.")
        print("RECORD VIDEO INITIAL CHECK PASSED")

        return

    if (
        OUTPUT_FILE.exists()
        and OUTPUT_FILE.stat().st_size > 0
    ):

        overwrite = input(
            "recording.mp4 sudah ada. Timpa video? (y/n): "
        )

        if overwrite.lower() != "y":
            print("Perekaman dibatalkan.")
            return

    # ======================================
    # 3. MEMBUKA KAMERA
    # ======================================

    cap = cv2.VideoCapture(CAMERA_INDEX)

    if not cap.isOpened():

        print("Kamera tidak dapat dibuka.")

        cap.release()

        return

    cap.set(
        cv2.CAP_PROP_FRAME_WIDTH,
        FRAME_WIDTH
    )

    cap.set(
        cv2.CAP_PROP_FRAME_HEIGHT,
        FRAME_HEIGHT
    )

    cap.set(
        cv2.CAP_PROP_FPS,
        FPS
    )

    actual_fps = cap.get(
        cv2.CAP_PROP_FPS
    )

    if not np.isfinite(actual_fps) or actual_fps <= 0:
        actual_fps = FPS

    writer = None

    recording = False

    frame_count = 0

    start_time = None

    print("\n=== CONTROLS ===")

    print("R   : Mulai merekam")
    print("Q   : Berhenti dan simpan")
    print("ESC : Keluar")

    # ======================================
    # 4. MEMBACA FRAME KAMERA
    # ======================================

    try:

        while True:

            ret, frame = cap.read()

            if not ret:

                print("Frame tidak dapat dibaca.")

                break

            height, width = frame.shape[:2]

            if width % 2 != 0:

                print("Lebar frame stereo tidak valid.")

                break

            # Salinan untuk tampilan preview

            preview = frame.copy()

            middle = width // 2

            # ==============================
            # 5. VISUALISASI PREVIEW
            # ==============================

            cv2.line(
                preview,
                (middle, 0),
                (middle, height - 1),
                (0, 255, 0),
                2
            )

            cv2.putText(
                preview,
                "LEFT CAMERA",
                (15, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

            cv2.putText(
                preview,
                "RIGHT CAMERA",
                (middle + 15, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

            # ==============================
            # 6. PROSES PEREKAMAN
            # ==============================

            if recording:

                writer.write(frame)

                frame_count += 1

                elapsed = (
                    time.perf_counter() - start_time
                )

                cv2.circle(
                    preview,
                    (20, 60),
                    7,
                    (0, 0, 255),
                    -1
                )

                cv2.putText(
                    preview,
                    f"REC {elapsed:.1f}s",
                    (35, 67),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 0, 255),
                    2
                )

            else:

                cv2.putText(
                    preview,
                    "Press R to Record",
                    (15, 65),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 255),
                    2
                )

            cv2.putText(
                preview,
                f"Resolution: {width}x{height}",
                (15, height - 15),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 255),
                2
            )

            cv2.imshow(
                WINDOW_NAME,
                preview
            )

            key = cv2.waitKey(1) & 0xFF

            # ==============================
            # 7. MULAI MEREKAM
            # ==============================

            if key == ord("r") and not recording:

                fourcc = cv2.VideoWriter_fourcc(
                    *"mp4v"
                )

                writer = cv2.VideoWriter(
                    str(OUTPUT_FILE),
                    fourcc,
                    actual_fps,
                    (width, height)
                )

                if not writer.isOpened():

                    print("Gagal membuat file video.")

                    break

                recording = True

                start_time = time.perf_counter()

                print("\nRECORDING STARTED")

                print(
                    "Actual resolution:",
                    width,
                    "x",
                    height
                )

                print("Video FPS:", actual_fps)

            # ==============================
            # 8. BERHENTI MEREKAM
            # ==============================

            elif key in (ord("q"), 27):

                break

    finally:

        cap.release()

        if writer is not None:
            writer.release()

        cv2.destroyAllWindows()

    # ======================================
    # 9. HASIL PEREKAMAN
    # ======================================

    print("\n=== RECORDING RESULT ===")

    if frame_count > 0:

        duration = frame_count / actual_fps

        print("Total frames:", frame_count)

        print(
            f"Video duration: {duration:.2f} seconds"
        )

        print("Saved to:", OUTPUT_FILE)

        print("RECORDING FINISHED")

    else:

        print("Belum ada video yang direkam.")


if __name__ == "__main__":

    main()
