"""
SENTINEL — Image Preprocessing Pipeline
Radiometric calibration, geometric correction, registration, denoising.
"""
import numpy as np
import cv2
from loguru import logger


def radiometric_calibration_ir(image: np.ndarray, gain: np.ndarray = None,
                                offset: np.ndarray = None) -> np.ndarray:
    """Non-uniformity correction for IR focal plane arrays."""
    img = image.astype(np.float64)
    if gain is not None and offset is not None:
        corrected = (img - offset) * gain
    else:
        mean_val = np.mean(img)
        std_val = np.std(img)
        corrected = (img - mean_val) / (std_val + 1e-10) * 50 + 128
    return np.clip(corrected, 0, 255).astype(np.uint8)


def toa_reflectance(image: np.ndarray, gain: float = 0.02, bias: float = -0.1,
                     sun_elevation: float = 45.0, earth_sun_distance: float = 1.0) -> np.ndarray:
    """Top-of-Atmosphere reflectance conversion for multispectral."""
    img = image.astype(np.float64)
    radiance = gain * img + bias
    theta = np.radians(90 - sun_elevation)
    reflectance = (np.pi * radiance * earth_sun_distance**2) / (1.0 * np.cos(theta) + 1e-10)
    return np.clip(reflectance * 255, 0, 255).astype(np.uint8)


def lee_filter(image: np.ndarray, window_size: int = 7) -> np.ndarray:
    """Refined Lee filter for SAR speckle suppression."""
    img = image.astype(np.float64)
    mean = cv2.blur(img, (window_size, window_size))
    sqr_mean = cv2.blur(img**2, (window_size, window_size))
    var = sqr_mean - mean**2
    overall_var = np.var(img)
    weight = np.clip(var / (var + overall_var + 1e-10), 0, 1)
    filtered = mean + weight * (img - mean)
    return np.clip(filtered, 0, 255).astype(np.uint8)


def adaptive_gaussian_ir(image: np.ndarray, sigma: float = 1.5) -> np.ndarray:
    """Spatially adaptive Gaussian for IR — preserves thermal edges."""
    edges = cv2.Canny(image, 50, 150)
    blurred = cv2.GaussianBlur(image, (0, 0), sigma)
    mask = (edges > 0).astype(np.float32)
    mask = cv2.GaussianBlur(mask, (5, 5), 1.0)
    result = (mask * image.astype(np.float32) + (1 - mask) * blurred.astype(np.float32))
    return np.clip(result, 0, 255).astype(np.uint8)


def clahe_enhancement(image: np.ndarray, clip_limit: float = 2.0,
                      grid_size: tuple = (8, 8)) -> np.ndarray:
    """CLAHE for visible imagery enhancement."""
    if len(image.shape) == 3:
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=grid_size)
        lab[:, :, 0] = clahe.apply(lab[:, :, 0])
        return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
    else:
        clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=grid_size)
        return clahe.apply(image)


def register_images(ref_image: np.ndarray, target_image: np.ndarray,
                    method: str = "orb") -> tuple:
    """Feature-based image registration using ORB/SIFT + phase correlation refinement."""
    ref_gray = cv2.cvtColor(ref_image, cv2.COLOR_BGR2GRAY) if len(ref_image.shape) == 3 else ref_image
    tgt_gray = cv2.cvtColor(target_image, cv2.COLOR_BGR2GRAY) if len(target_image.shape) == 3 else target_image

    if method == "sift":
        detector = cv2.SIFT_create(nfeatures=5000)
    else:
        detector = cv2.ORB_create(nfeatures=5000)

    kp1, desc1 = detector.detectAndCompute(ref_gray, None)
    kp2, desc2 = detector.detectAndCompute(tgt_gray, None)

    if desc1 is None or desc2 is None:
        return target_image, 999.0

    if method == "sift":
        matcher = cv2.BFMatcher(cv2.NORM_L2)
    else:
        matcher = cv2.BFMatcher(cv2.NORM_HAMMING)

    matches = matcher.knnMatch(desc1, desc2, k=2)
    good = [m for m, n in matches if m.distance < 0.75 * n.distance]

    if len(good) < 10:
        return target_image, 999.0

    src_pts = np.float32([kp1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
    dst_pts = np.float32([kp2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
    M, mask = cv2.findHomography(dst_pts, src_pts, cv2.RANSAC, 5.0)

    if M is None:
        return target_image, 999.0

    h, w = ref_gray.shape[:2]
    registered = cv2.warpPerspective(target_image, M, (w, h))

    # Compute registration error
    inliers = mask.ravel().astype(bool)
    errors = np.sqrt(np.sum((src_pts[inliers] - dst_pts[inliers])**2, axis=2))
    mean_error = float(np.mean(errors)) if len(errors) > 0 else 999.0

    logger.info(f"Registration completed: {len(good)} matches, error={mean_error:.2f}px")
    return registered, mean_error
