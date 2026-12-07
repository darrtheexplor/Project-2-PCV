import cv2
import numpy as np
from pathlib import Path

from rectification import StereoRectification
from disparity import StereoDisparity

BASE = Path(__file__).resolve().parent.parent
VIDEO = BASE / "videos" / "recording.mp4"
RESULTS = BASE / "results"

RESULTS.mkdir(exist_ok=True)


def main():
    print("=== STEREO DISPARITY MAP ===")

    rect = StereoRectification()
    stereo = StereoDisparity()

    cap = cv2.VideoCapture(str(VIDEO))
    writer = None
    count = 0

    try:
        if not cap.isOpened():
            print("Video tidak dapat dibuka.")
            return

        fps = cap.get(cv2.CAP_PROP_FPS)

        if not np.isfinite(fps) or fps <= 0:
            fps = 30

        print("Video berhasil dibuka.")
        print("S: Simpan gambar | Q: Berhenti")

        cv2.namedWindow("Disparity Map", cv2.WINDOW_NORMAL)

        while True:
            ok, frame = cap.read()

            if not ok:
                break

            # Pisahkan gambar kiri dan kanan
            left, right = np.hsplit(frame, 2)

            # Stereo rectification
            left, right = rect.rectify(left, right)

            # Hitung disparity
            disparity = stereo.compute_disparity(left, right)

            # Visualisasi disparity
            color = stereo.visualize_disparity(disparity)

            if writer is None:
                writer = cv2.VideoWriter(
                    str(RESULTS / "disparity_video.mp4"),
                    cv2.VideoWriter_fourcc(*"mp4v"),
                    fps,
                    color.shape[1::-1]
                )

                if not writer.isOpened():
                    print("Gagal membuat video disparity.")
                    break

            writer.write(color)
            count += 1

            if count == 1:
                cv2.imwrite(
                    str(RESULTS / "disparity_map.jpg"),
                    color
                )

            cv2.imshow("Disparity Map", color)

            key = cv2.waitKey(max(1, int(1000 / fps))) & 255

            if key == ord("s"):
                cv2.imwrite(
                    str(RESULTS / "disparity_map.jpg"),
                    color
                )
                print("Gambar disparity tersimpan.")

            if key in (ord("q"), 27):
                break

    finally:
        cap.release()

        if writer is not None:
            writer.release()

        cv2.destroyAllWindows()

    print("=== DISPARITY FINISHED ===")
    print("Total frame:", count)


if __name__ == "__main__":
    main()