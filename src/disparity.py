import cv2
import numpy as np


class StereoDisparity:
    def __init__(self, num_disparities=128, block_size=5):
        if num_disparities <= 0 or num_disparities % 16 or block_size < 3 or block_size % 2 == 0:
            raise ValueError('Disparity kelipatan 16; block size ganjil >= 3.')
        self.num_disparities, self.block_size = num_disparities, block_size
        self.stereo = cv2.StereoSGBM_create(
            minDisparity=0, numDisparities=num_disparities, blockSize=block_size,
            P1=8 * block_size**2, P2=32 * block_size**2, disp12MaxDiff=1,
            uniquenessRatio=10, speckleWindowSize=100, speckleRange=2,
            preFilterCap=31, mode=cv2.STEREO_SGBM_MODE_SGBM_3WAY)

    def compute_disparity(self, left, right):
        if left.shape != right.shape or left.shape[1] <= self.num_disparities:
            raise ValueError('Ukuran stereo tidak sesuai dengan rentang disparity.')
        a, b = [cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in (left, right)]
        return self.stereo.compute(a, b).astype(np.float32) / 16.0

    def visualize_disparity(self, disparity):
        valid = np.isfinite(disparity) & (disparity > 0)
        image = np.zeros(disparity.shape, np.uint8)
        image[valid] = np.clip(disparity[valid] * 255 / self.num_disparities, 0, 255)
        color = cv2.applyColorMap(image, cv2.COLORMAP_JET)
        color[~valid] = 0
        return color

    def compute_depth(self, disparity, focal_length, baseline):
        if focal_length <= 0 or baseline <= 0:
            raise ValueError('Focal length dan baseline harus positif.')
        z = np.full(disparity.shape, np.nan, np.float32)
        valid = np.isfinite(disparity) & (disparity > 0)
        z[valid] = focal_length * baseline / disparity[valid]  # mm
        return z

    def compute_3d(self, disparity, Q):
        xyz = cv2.reprojectImageTo3D(disparity, Q)
        invalid = (~np.isfinite(disparity) | (disparity <= 0) |
                   ~np.isfinite(xyz).all(axis=2) | (xyz[:, :, 2] <= 0))
        xyz[invalid] = np.nan
        return xyz


if __name__ == '__main__':
    d = np.array([[40, 20, 0]], np.float32)
    z = StereoDisparity().compute_depth(d, 800, 60)
    assert np.allclose(z[0, :2], [1200, 2400]) and np.isnan(z[0, 2])
    print('SIMULATION - Depth (cm):', z / 10)
    print('DISPARITY READY')
