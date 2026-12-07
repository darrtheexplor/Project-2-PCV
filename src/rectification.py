import cv2
import numpy as np
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
CALIBRATION_FILE = BASE / 'calibration' / 'calibration_data.npz'


class StereoRectification:
    def __init__(self, calibration_file=CALIBRATION_FILE):
        with np.load(calibration_file) as data:
            for key in ('K_left', 'D_left', 'K_right', 'D_right', 'R1', 'R2', 'P1', 'P2', 'Q'):
                setattr(self, key, data[key])
            self.image_size = tuple(map(int, data['image_size']))
            self.baseline = float(data['baseline'])
        self.left_map = cv2.initUndistortRectifyMap(
            self.K_left, self.D_left, self.R1, self.P1, self.image_size, cv2.CV_32FC1)
        self.right_map = cv2.initUndistortRectifyMap(
            self.K_right, self.D_right, self.R2, self.P2, self.image_size, cv2.CV_32FC1)

    def rectify(self, left, right):
        if left.shape[1::-1] != self.image_size or right.shape[1::-1] != self.image_size:
            raise ValueError('Resolusi video berbeda dari kalibrasi.')
        return (cv2.remap(left, *self.left_map, cv2.INTER_LINEAR),
                cv2.remap(right, *self.right_map, cv2.INTER_LINEAR))

    def draw_epipolar_lines(self, left, right, spacing=40):
        image = np.hstack((left, right))
        for y in range(0, image.shape[0], spacing):
            cv2.line(image, (0, y), (image.shape[1] - 1, y), (0, 255, 0), 1)
        return image


if __name__ == '__main__':
    print('=== STEREO RECTIFICATION ===')
    if not CALIBRATION_FILE.exists() or not CALIBRATION_FILE.stat().st_size:
        print('File kalibrasi belum tersedia.')
    else:
        rect = StereoRectification()
        print('RECTIFICATION READY:', rect.image_size)
