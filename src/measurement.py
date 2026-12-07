import cv2
import numpy as np


class StereoMeasurement:
    def __init__(self, radius=3):
        self.radius = radius

    def get_3d_point(self, xyz, point):
        x, y = map(int, point)
        h, w = xyz.shape[:2]
        if not (0 <= x < w and 0 <= y < h):
            return None
        center = xyz[y, x]
        if not np.isfinite(center).all() or center[2] <= 0:
            return None
        r = self.radius
        region = xyz[max(0, y-r):y+r+1, max(0, x-r):x+r+1].reshape(-1, 3)
        valid = (np.isfinite(region).all(axis=1) & (region[:, 2] > 0) &
                 (np.abs(region[:, 2] - center[2]) <= max(30, center[2]*0.03)))
        if valid.sum() < 3:
            return None
        return center * (np.median(region[valid, 2]) / center[2])

    def distance_cm(self, a, b):
        if a is None or b is None or not np.isfinite(a).all() or not np.isfinite(b).all():
            return None
        return float(np.linalg.norm(np.asarray(a) - np.asarray(b)) / 10)

    def depth_cm(self, xyz, point):
        p = self.get_3d_point(xyz, point)
        return None if p is None else float(p[2] / 10)

    def measure_subject(self, xyz, head, foot):
        return self.distance_cm(self.get_3d_point(xyz, head), self.get_3d_point(xyz, foot))

    def measure_object(self, xyz, origin, length_point, width_point, height_point):
        a = self.get_3d_point(xyz, origin)
        return {key: self.distance_cm(a, self.get_3d_point(xyz, p))
                for key, p in zip(('length_cm', 'width_cm', 'height_cm'),
                                  (length_point, width_point, height_point))}

    def draw_measurement(self, frame, a, b, value, label, color=(0, 255, 0)):
        a, b = tuple(map(int, a)), tuple(map(int, b))
        cv2.line(frame, a, b, color, 2)
        for p in (a, b):
            cv2.circle(frame, p, 4, color, -1)
        pos = ((a[0]+b[0])//2 + 5, max(20, (a[1]+b[1])//2 - 5))
        text = label + (': N/A' if value is None else f': {value:.2f} cm')
        cv2.putText(frame, text, pos, cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 3)
        cv2.putText(frame, text, pos, cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
        return frame

    def calculate_error(self, actual_cm, measured_cm):
        if (measured_cm is None or not np.isfinite(measured_cm) or
                not np.isfinite(actual_cm) or actual_cm <= 0):
            return None
        error = abs(measured_cm - actual_cm)
        return {'absolute_error_cm': error, 'percentage_error': 100 * error / actual_cm}


if __name__ == '__main__':
    m = StereoMeasurement()
    sizes = [m.distance_cm([0, 0, 2000], [0, 1600, 2000]),
             m.distance_cm([0, 0, 1500], [300, 0, 1500]),
             m.distance_cm([0, 0, 1500], [0, 0, 1700]),
             m.distance_cm([0, 0, 1500], [0, 150, 1500])]
    assert np.allclose(sizes, [160, 30, 20, 15])
    error = m.calculate_error(162, sizes[0])
    assert np.isclose(error['percentage_error'], 100*2/162)
    print('SIMULATION - Height, length, width, object height (cm):', sizes)
    print(f"Error: {error['percentage_error']:.2f}%")
    print('MEASUREMENT READY')
