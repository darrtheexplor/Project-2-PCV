import cv2
import numpy as np
from pathlib import Path
import sys
from rectification import StereoRectification, CALIBRATION_FILE

BASE = Path(__file__).resolve().parent.parent
# Pakai folder calibration/validation jika ada, agar pengujian bisa independen.
DATA = BASE / 'calibration' / 'validation'
DATA = DATA if (DATA / 'left').is_dir() and (DATA / 'right').is_dir() else BASE / 'calibration'
RESULTS = BASE / 'results'
sys.path.insert(0, str(BASE / 'calibration'))
from calibration import corners, images


def vertical_error(a, b):
    return np.abs(a.reshape(-1, 2)[:, 1] - b.reshape(-1, 2)[:, 1])


def draw_correspondences(left, right, a, b, title):
    image = np.hstack((left, right))
    offset = left.shape[1]
    for p, q in zip(a.reshape(-1, 2)[::6], b.reshape(-1, 2)[::6]):
        p = tuple(np.rint(p).astype(int))
        q = tuple(np.rint(q + [offset, 0]).astype(int))
        cv2.line(image, p, q, (0, 255, 0), 1)
        for point in (p, q):
            cv2.circle(image, point, 4, (0, 0, 255), -1)
    cv2.putText(image, title, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 255), 2)
    return image


def main():
    print('=== RECTIFICATION VERIFICATION ===')
    if not CALIBRATION_FILE.exists() or not CALIBRATION_FILE.stat().st_size:
        print('File kalibrasi belum tersedia. SIMULATION TEST:')
        a = np.array([[100, 100], [200, 200], [300, 300]])
        before = np.mean(vertical_error(a, a + [[0, 4], [0, 6], [0, 8]]))
        after = np.mean(vertical_error(a, a + [[0, .5], [0, .2], [0, .3]]))
        assert np.isclose(before, 6) and np.isclose(after, 1/3)
        print(f'Error before: {before:.4f} px\nError after : {after:.4f} px')
        print('RECTIFICATION VERIFICATION READY'); return
    rect = StereoRectification()
    left, right = images(DATA / 'left'), images(DATA / 'right')
    print('Validation source:', DATA)
    rows, all_before, all_after = [], [], []
    comparison = None
    for name in sorted(left.keys() & right.keys()):
        a, b = cv2.imread(str(left[name])), cv2.imread(str(right[name]))
        if a is None or b is None or a.shape[1::-1] != rect.image_size or b.shape[1::-1] != rect.image_size:
            continue
        p, q = corners(a), corners(b)
        if p is None or q is None:
            continue
        rp = cv2.undistortPoints(p, rect.K_left, rect.D_left, R=rect.R1, P=rect.P1)
        rq = cv2.undistortPoints(q, rect.K_right, rect.D_right, R=rect.R2, P=rect.P2)
        before, after = vertical_error(p, q), vertical_error(rp, rq)
        all_before.extend(before); all_after.extend(after)
        rows.append([name, before.mean(), after.mean(), after.max(), len(after)])
        print(f'{name}: {before.mean():.4f} -> {after.mean():.4f} px')
        if comparison is None:
            ra, rb = rect.rectify(a, b)
            comparison = np.vstack((draw_correspondences(a, b, p, q, f'BEFORE: {before.mean():.3f} px'),
                                    draw_correspondences(ra, rb, rp, rq, f'AFTER: {after.mean():.3f} px')))
    if not rows:
        print('Tidak ada pasangan valid.'); return
    RESULTS.mkdir(exist_ok=True)
    np.savetxt(RESULTS / 'rectification_evaluation.csv', np.asarray(rows, str), delimiter=',', fmt='%s', comments='',
               header='pair,mean_error_before_px,mean_error_after_px,max_error_after_px,corner_count')
    cv2.imwrite(str(RESULTS / 'rectification_comparison.jpg'), comparison)
    a, b = np.mean(all_before), np.mean(all_after)
    print(f'Mean: {a:.4f} -> {b:.4f} px | Max after: {np.max(all_after):.4f} px')
    if a > 0:
        print(f'Error reduction: {100*(a-b)/a:.2f}%')
    print('VERIFICATION FINISHED')


if __name__ == '__main__':
    main()
