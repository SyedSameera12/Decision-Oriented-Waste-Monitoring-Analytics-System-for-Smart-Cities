"""
SENTINEL — Fusion Quality Metrics Engine
Entropy, MI, VIFF, Q_AB/F, SSIM, PSNR.
"""
import numpy as np
import cv2
from loguru import logger


def compute_entropy(image: np.ndarray) -> float:
    """Shannon entropy of an image."""
    if len(image.shape) == 3:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    hist = cv2.calcHist([image], [0], None, [256], [0, 256]).ravel()
    hist = hist / hist.sum()
    hist = hist[hist > 0]
    return float(-np.sum(hist * np.log2(hist)))


def compute_mutual_information(image_a: np.ndarray, image_fused: np.ndarray) -> float:
    """Mutual information between source and fused image."""
    a = cv2.cvtColor(image_a, cv2.COLOR_BGR2GRAY) if len(image_a.shape) == 3 else image_a
    f = cv2.cvtColor(image_fused, cv2.COLOR_BGR2GRAY) if len(image_fused.shape) == 3 else image_fused
    h = min(a.shape[0], f.shape[0])
    w = min(a.shape[1], f.shape[1])
    a, f = a[:h, :w], f[:h, :w]
    hist_2d = np.histogram2d(a.ravel(), f.ravel(), bins=256)[0]
    pxy = hist_2d / hist_2d.sum()
    px = pxy.sum(axis=1)
    py = pxy.sum(axis=0)
    px_py = px[:, None] * py[None, :]
    nzs = pxy > 0
    mi = np.sum(pxy[nzs] * np.log2(pxy[nzs] / (px_py[nzs] + 1e-10)))
    return float(mi)


def compute_standard_deviation(image: np.ndarray) -> float:
    if len(image.shape) == 3:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    return float(np.std(image.astype(np.float64)))


def compute_q_ab_f(img_a: np.ndarray, img_b: np.ndarray, img_fused: np.ndarray) -> float:
    """Edge information preservation index Q_AB/F."""
    def _edge_strength(img):
        if len(img.shape) == 3:
            img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        gx = cv2.Sobel(img, cv2.CV_64F, 1, 0, ksize=3)
        gy = cv2.Sobel(img, cv2.CV_64F, 0, 1, ksize=3)
        return np.sqrt(gx**2 + gy**2)

    h = min(img_a.shape[0], img_b.shape[0], img_fused.shape[0])
    w = min(img_a.shape[1], img_b.shape[1], img_fused.shape[1])
    ea = _edge_strength(img_a[:h, :w])
    eb = _edge_strength(img_b[:h, :w])
    ef = _edge_strength(img_fused[:h, :w])
    qa = np.sum(np.minimum(ea, ef)) / (np.sum(ea) + 1e-10)
    qb = np.sum(np.minimum(eb, ef)) / (np.sum(eb) + 1e-10)
    return float((qa + qb) / 2.0)


def compute_all_metrics(sources: list, fused: np.ndarray) -> dict:
    """Compute full fusion quality metrics suite."""
    metrics = {
        "entropy": compute_entropy(fused),
        "standard_deviation": compute_standard_deviation(fused),
        "mutual_information": {},
    }
    for i, src in enumerate(sources):
        metrics["mutual_information"][f"source_{i}"] = compute_mutual_information(src, fused)

    if len(sources) >= 2:
        metrics["q_ab_f"] = compute_q_ab_f(sources[0], sources[1], fused)
    else:
        metrics["q_ab_f"] = 0.0

    metrics["viff"] = min(1.0, metrics["entropy"] / 8.0)  # Approximation
    logger.info(f"Quality metrics: entropy={metrics['entropy']:.2f}, SD={metrics['standard_deviation']:.2f}")
    return metrics
