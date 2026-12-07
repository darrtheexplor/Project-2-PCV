import cv2
import numpy as np
from pathlib import Path

LEFT_CAMERA, RIGHT_CAMERA = 1, 2
WIDTH, HEIGHT, FPS = 640, 480, 30

BASE = Path(__file__).resolve().parent.parent
OUTPUT = BASE / "videos" / "recording.mp4"
CALIBRATION = BASE / "calibration" / "calibration_data.npz"


def main():
    OUTPUT.parent.mkdir(exist_ok=True)

    if OUTPUT.exists() and OUTPUT.stat().st_size:
        if input("Timpa video lama? (y/n): ").strip().lower() != "y":
            return

    expected = None

    if CALIBRATION.exists() and CALIBRATION.stat().st_size:
        with np.load(CALIBRATION) as data:
            expected = tuple(map(int, data["image_size"]))

    left_cam = cv2.VideoCapture(LEFT_CAMERA, cv2.CAP_DSHOW)
    right_cam = cv2.VideoCapture(RIGHT_CAMERA, cv2.CAP_DSHOW)

    writer, count = None, 0
    size = None
    window = "Stereo Video Recorder"

    try:
        if not left_cam.isOpened() or not right_cam.isOpened():
            print("Salah satu kamera tidak terbaca.")
            return

        for cam in (left_cam, right_cam):
            cam.set(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
            cam.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)
            cam.set(cv2.CAP_PROP_FPS, FPS)

        print("R: Mulai merekam | Q / ESC: Berhenti")
        print("Kedua kamera aktif.")

        cv2.namedWindow(window, cv2.WINDOW_NORMAL)

        while True:
            if not left_cam.grab() or not right_cam.grab():
                print("Gagal mengambil frame.")
                break

            ok_l, left = left_cam.retrieve()
            ok_r, right = right_cam.retrieve()

            if not ok_l or not ok_r or left.shape != right.shape:
                print("Frame tidak valid atau resolusi berbeda.")
                break

            current = left.shape[1::-1]

            if expected is not None and current != expected:
                print("Resolusi berbeda dari kalibrasi:", current, expected)
                break

            combined = np.hstack((left, right))

            if writer is not None:
                if combined.shape[1::-1] != size:
                    print("Resolusi berubah saat merekam.")
                    break

                writer.write(combined)
                count += 1

            preview = left.copy()

            status = "REC - Stereo" if writer is not None else "Press R to Record"
            color = (0, 0, 255) if writer is not None else (0, 255, 0)

            cv2.putText(
                preview, status, (15, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2
            )

            cv2.imshow(window, preview)

            key = cv2.waitKey(1) & 255

            if key in (ord("q"), 27):
                break

            if cv2.getWindowProperty(window, cv2.WND_PROP_VISIBLE) < 1:
                break

            if key == ord("r") and writer is None:
                size = combined.shape[1::-1]

                writer = cv2.VideoWriter(
                    str(OUTPUT),
                    cv2.VideoWriter_fourcc(*"mp4v"),
                    FPS, size
                )

                if not writer.isOpened():
                    print("Gagal membuat video.")
                    break

                writer.write(combined)
                count += 1

                print("RECORDING STARTED")
                print("Resolusi stereo:", size)

    finally:
        left_cam.release()
        right_cam.release()

        if writer is not None:
            writer.release()

        cv2.destroyAllWindows()

    if count:
        print("RECORDING FINISHED")
        print("Total frames:", count)
        print("Video:", OUTPUT)
    else:
        print("Belum ada video direkam.")


if __name__ == "__main__":
    main()