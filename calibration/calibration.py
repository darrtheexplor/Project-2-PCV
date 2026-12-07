import cv2
import numpy as np
from pathlib import Path

BOARD = (9, 6)  # 10 x 7 kotak
SQUARE = 25.0  # mm
BASE = Path(__file__).resolve().parent
CRITERIA = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_MAX_ITER, 100, 0.001)


def corners(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    ok, pts = cv2.findChessboardCorners(gray, BOARD)
    return cv2.cornerSubPix(gray, pts, (11, 11), (-1, -1), CRITERIA) if ok else None


def images(folder):
    return {p.stem: p for p in folder.glob('*')
            if p.suffix.lower() in ('.png', '.jpg', '.jpeg', '.bmp')}


def main():
    print('=== STEREO CAMERA CALIBRATION ===')
    left, right = images(BASE / 'left'), images(BASE / 'right')
    pairs = sorted(left.keys() & right.keys())
    print('Chessboard:', BOARD, '| Square:', SQUARE, 'mm | Pairs:', len(pairs))
    if not pairs:
        print('Belum ada pasangan gambar kalibrasi.')
        return

    obj = np.zeros((BOARD[0] * BOARD[1], 3), np.float32)
    obj[:, :2] = np.mgrid[:BOARD[0], :BOARD[1]].T.reshape(-1, 2) * SQUARE
    objects, lp, rp = [], [], []
    size = None
    for name in pairs:
        a, b = cv2.imread(str(left[name])), cv2.imread(str(right[name]))
        if a is None or b is None or a.shape != b.shape:
            continue
        wh = a.shape[1::-1]
        if size is not None and wh != size:
            continue
        ca, cb = corners(a), corners(b)
        if ca is None or cb is None:
            print('[SKIP]', name)
            continue
        size = wh
        objects.append(obj.copy()); lp.append(ca); rp.append(cb)
        print('[OK]', name)

    print('Pasangan valid:', len(objects))
    if len(objects) < 10:
        print('Butuh minimal 10 pasangan valid; target 20-30.')
        return

    err_l, K_left, D_left, _, _ = cv2.calibrateCamera(objects, lp, size, None, None)
    err_r, K_right, D_right, _, _ = cv2.calibrateCamera(objects, rp, size, None, None)
    err_s, K_left, D_left, K_right, D_right, R, T, E, F = cv2.stereoCalibrate(
        objects, lp, rp, K_left, D_left, K_right, D_right, size,
        criteria=CRITERIA, flags=cv2.CALIB_FIX_INTRINSIC)
    R1, R2, P1, P2, Q, roi1, roi2 = cv2.stereoRectify(
        K_left, D_left, K_right, D_right, size, R, T,
        flags=cv2.CALIB_ZERO_DISPARITY, alpha=0)
    baseline = np.linalg.norm(T)
    if baseline <= 0 or P2[0, 3] >= 0 or abs(P2[1, 3]) > abs(P2[0, 3]):
        raise ValueError('Stereo harus horizontal, urutan kamera kiri-kanan benar.')
    output = BASE / 'calibration_data.npz'
    np.savez(output, K_left=K_left, D_left=D_left, K_right=K_right, D_right=D_right,
             R=R, T=T, E=E, F=F, R1=R1, R2=R2, P1=P1, P2=P2, Q=Q,
             roi1=roi1, roi2=roi2, baseline=baseline, image_size=size,
             rms_left=err_l, rms_right=err_r, rms_stereo=err_s,
             square_size=SQUARE, chessboard_size=BOARD)
    print(f'RMS L/R/S: {err_l:.4f} / {err_r:.4f} / {err_s:.4f} px')
    print(f'Baseline: {baseline:.2f} mm | Focal: {P1[0, 0]:.2f} px | Size: {size}')
    print('CALIBRATION SUCCESS:', output)


if __name__ == '__main__':
    main()
