
import cv2
import numpy as np
from pathlib import Path


# ==========================================
# 1. KONFIGURASI
# ==========================================

CHESSBOARD_SIZE = (9, 6)
SQUARE_SIZE = 25.0

CAMERA_INDEX = 0

# Resolusi sementara video stereo side-by-side

FRAME_WIDTH = 1280
FRAME_HEIGHT = 480

TARGET_PAIRS = 30

BASE_DIR = Path(__file__).resolve().parent

LEFT_DIR = BASE_DIR / "left"
RIGHT_DIR = BASE_DIR / "right"

LEFT_DIR.mkdir(exist_ok=True)
RIGHT_DIR.mkdir(exist_ok=True)


# ==========================================
# 2. SPLIT STEREO FRAME
# ==========================================

def split_frame(frame):

    width = frame.shape[1]

    if width % 2 != 0:
        raise ValueError(
            "Lebar frame stereo harus genap."
        )

    middle = width // 2

    left = frame[:, :middle]
    right = frame[:, middle:]

    return left, right


# ==========================================
# 3. DETEKSI CHESSBOARD
# ==========================================

def detect_chessboard(frame):

    gray = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2GRAY
    )

    found, corners = cv2.findChessboardCorners(
        gray,
        CHESSBOARD_SIZE,
        None
    )

    return found, corners


# ==========================================
# 4. PROGRAM CAPTURE
# ==========================================

def main():

    print("=== CAPTURE CALIBRATION ===")

    print("Chessboard:", CHESSBOARD_SIZE)
    print("Square size:", SQUARE_SIZE, "mm")

    print("\nPastikan kamera stereo terhubung.")
    print("Program mengasumsikan format side-by-side.")

    confirm = input(
        "Apakah kamera stereo lab sudah terhubung? (y/n): "
    )

    if confirm.lower() != "y":

        print("Kamera stereo belum digunakan.")
        print("CAPTURE INITIAL CHECK PASSED")

        return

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

    existing_left = {
        p.stem for p in LEFT_DIR.glob("*.png")
    }

    existing_right = {
        p.stem for p in RIGHT_DIR.glob("*.png")
    }

    count = len(
        existing_left & existing_right
    )

    used_names = existing_left | existing_right

    next_index = 1

    print("\nSPACE : Simpan pasangan gambar")
    print("Q     : Keluar")
    print("Target:", TARGET_PAIRS, "pasangan")

    try:

        while True:

            ret, frame = cap.read()

            if not ret:

                print("Frame tidak dapat dibaca.")

                break

            left, right = split_frame(frame)

            found_left, corners_left = (
                detect_chessboard(left)
            )

            found_right, corners_right = (
                detect_chessboard(right)
            )

            preview_left = left.copy()
            preview_right = right.copy()

            if found_left:

                cv2.drawChessboardCorners(
                    preview_left,
                    CHESSBOARD_SIZE,
                    corners_left,
                    found_left
                )

            if found_right:

                cv2.drawChessboardCorners(
                    preview_right,
                    CHESSBOARD_SIZE,
                    corners_right,
                    found_right
                )

            combined = np.hstack(
                (preview_left, preview_right)
            )

            ready = found_left and found_right

            if ready:

                status = "READY - Press SPACE"
                color = (0, 255, 0)

            else:

                status = "Chessboard not detected"
                color = (0, 0, 255)

            cv2.putText(
                combined,
                status,
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                color,
                2
            )

            cv2.putText(
                combined,
                f"Pairs: {count}/{TARGET_PAIRS}",
                (10, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2
            )

            cv2.imshow(
                "Stereo Calibration Capture",
                combined
            )

            key = cv2.waitKey(1) & 0xFF

            # SPACE untuk menyimpan gambar

            if key == 32:

                if ready:

                    while (
                        f"pair_{next_index:03d}"
                        in used_names
                    ):

                        next_index += 1

                    name = f"pair_{next_index:03d}"

                    left_path = LEFT_DIR / f"{name}.png"
                    right_path = RIGHT_DIR / f"{name}.png"

                    saved_left = cv2.imwrite(
                        str(left_path),
                        left
                    )

                    saved_right = cv2.imwrite(
                        str(right_path),
                        right
                    )

                    if saved_left and saved_right:

                        count += 1

                        used_names.add(name)

                        print(
                            f"[SAVED] {name}"
                        )

                    else:

                        left_path.unlink(missing_ok=True)
                        right_path.unlink(missing_ok=True)

                        print("[FAIL] Gagal menyimpan")

                else:

                    print(
                        "Chessboard harus terlihat "
                        "pada kedua kamera."
                    )

            elif key in (ord("q"), 27):

                break

    finally:

        cap.release()

        cv2.destroyAllWindows()

    print("\n=== CAPTURE RESULT ===")

    print("Total pasangan PNG:", count)

    print("Folder left:", LEFT_DIR)
    print("Folder right:", RIGHT_DIR)

    print("CAPTURE FINISHED")


if __name__ == "__main__":

    main()
