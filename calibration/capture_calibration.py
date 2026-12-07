import cv2
from pathlib import Path

BOARD = (9, 6)

LEFT_CAMERA = 1
RIGHT_CAMERA = 2

WIDTH, HEIGHT, FPS = 640, 480, 30

BASE = Path(__file__).resolve().parent
LEFT = BASE / "left"
RIGHT = BASE / "right"

LEFT.mkdir(exist_ok=True)
RIGHT.mkdir(exist_ok=True)


def main():
    cam_left = cv2.VideoCapture(LEFT_CAMERA, cv2.CAP_DSHOW)
    cam_right = cv2.VideoCapture(RIGHT_CAMERA, cv2.CAP_DSHOW)

    try:
        if not cam_left.isOpened():
            print("Kamera kiri tidak terbaca.")
            return

        if not cam_right.isOpened():
            print("Kamera kanan tidak terbaca.")
            return

        for cam in (cam_left, cam_right):
            cam.set(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
            cam.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)
            cam.set(cv2.CAP_PROP_FPS, FPS)

        used = {p.stem for d in (LEFT, RIGHT) for p in d.glob("*.png")}
        count = len({p.stem for p in LEFT.glob("*.png")} &
                    {p.stem for p in RIGHT.glob("*.png")})
        index = 1

        cv2.namedWindow("LEFT CAMERA")
        cv2.namedWindow("RIGHT CAMERA")

        cv2.moveWindow("LEFT CAMERA", 20, 50)
        cv2.moveWindow("RIGHT CAMERA", 680, 50)

        print("Kedua kamera berhasil dibuka.")
        print("SPACE: Simpan | Q: Keluar")

        while True:
            grab_l = cam_left.grab()
            grab_r = cam_right.grab()

            if not grab_l or not grab_r:
                print("Gagal mengambil frame kamera.")
                break

            ok_l, left = cam_left.retrieve()
            ok_r, right = cam_right.retrieve()

            if not ok_l or not ok_r:
                print("Frame tidak terbaca.")
                break

            if left.shape != right.shape:
                print("Resolusi kamera kiri dan kanan berbeda.")
                break

            previews = [left.copy(), right.copy()]
            ready = True

            for image in previews:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                found, corners = cv2.findChessboardCorners(gray, BOARD)

                ready &= found

                if found:
                    cv2.drawChessboardCorners(
                        image, BOARD, corners, found
                    )

            status = "READY - SPACE" if ready else "Board not found"
            color = (0, 255, 0) if ready else (0, 0, 255)

            for image, label in zip(previews, ["LEFT", "RIGHT"]):
                cv2.putText(
                    image, f"{label} | {status} | {count}/30",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX,
                    0.6, color, 2
                )

            cv2.imshow("LEFT CAMERA", previews[0])
            cv2.imshow("RIGHT CAMERA", previews[1])

            key = cv2.waitKey(1) & 255

            if key in (ord("q"), 27):
                break

            if key == 32 and ready:
                while f"pair_{index:03d}" in used:
                    index += 1

                name = f"pair_{index:03d}"
                a = LEFT / f"{name}.png"
                b = RIGHT / f"{name}.png"

                if cv2.imwrite(str(a), left) and cv2.imwrite(str(b), right):
                    used.add(name)
                    count += 1
                    print("[SAVED]", name)
                else:
                    a.unlink(missing_ok=True)
                    b.unlink(missing_ok=True)
                    print("Gagal menyimpan pasangan.")

        print("Total pasangan:", count)

    finally:
        cam_left.release()
        cam_right.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()