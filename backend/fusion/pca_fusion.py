"""
SENTINEL — PCA Pansharpening Fusion
Gram-Schmidt and modified IHS variants for multispectral-panchromatic fusion.
"""
import numpy as np
import cv2
from loguru import logger


def pca_fusion(ms_image: np.ndarray, pan_image: np.ndarray,
               variant: str = "gram_schmidt", histogram_match: bool = True) -> np.ndarray:
    """
    PCA-based pansharpening fusion.
    Args:
        ms_image: Multispectral image (H, W, B) at coarse resolution
        pan_image: Panchromatic image (H, W) at fine resolution
        variant: gram_schmidt | ihs
        histogram_match: Whether to histogram-match pan to PC1
    Returns:
        Pansharpened multispectral image at panchromatic resolution
    """
    # Upsample multispectral to panchromatic resolution
    h_pan, w_pan = pan_image.shape[:2]
    ms_upsampled = cv2.resize(ms_image, (w_pan, h_pan), interpolation=cv2.INTER_CUBIC)

    if variant == "ihs":
        return _ihs_fusion(ms_upsampled, pan_image, histogram_match)
    else:
        return _gram_schmidt_fusion(ms_upsampled, pan_image, histogram_match)


def _gram_schmidt_fusion(ms: np.ndarray, pan: np.ndarray, hist_match: bool) -> np.ndarray:
    bands = ms.shape[2] if len(ms.shape) > 2 else 1
    ms_float = ms.astype(np.float64)
    pan_float = pan.astype(np.float64)

    # Reshape to 2D (pixels x bands)
    h, w = ms_float.shape[:2]
    pixels = ms_float.reshape(-1, bands)

    # Compute mean and center
    mean = np.mean(pixels, axis=0)
    centered = pixels - mean

    # Covariance and PCA
    cov = np.cov(centered.T)
    eigenvalues, eigenvectors = np.linalg.eigh(cov)
    idx = np.argsort(eigenvalues)[::-1]
    eigenvectors = eigenvectors[:, idx]

    # Transform to PC space
    pc_data = centered @ eigenvectors

    # Histogram match pan to PC1
    if hist_match:
        pan_matched = _histogram_match(pan_float.ravel(), pc_data[:, 0])
    else:
        pan_matched = pan_float.ravel()

    # Replace PC1 with pan
    pc_data[:, 0] = pan_matched

    # Inverse PCA transform
    reconstructed = (pc_data @ eigenvectors.T) + mean
    result = reconstructed.reshape(h, w, bands)
    result = np.clip(result, 0, 255).astype(np.uint8)

    logger.info("Gram-Schmidt PCA pansharpening completed")
    return result


def _ihs_fusion(ms: np.ndarray, pan: np.ndarray, hist_match: bool) -> np.ndarray:
    if ms.shape[2] < 3:
        return ms

    # Use first 3 bands for IHS
    rgb = ms[:, :, :3].astype(np.float64)

    # RGB to IHS
    I = np.mean(rgb, axis=2)
    v1 = (-rgb[:, :, 0] + rgb[:, :, 1]) / np.sqrt(2)
    v2 = (-rgb[:, :, 0] - rgb[:, :, 1] + 2 * rgb[:, :, 2]) / np.sqrt(6)

    # Replace I with pan
    pan_float = pan.astype(np.float64)
    if hist_match:
        pan_float = _histogram_match_2d(pan_float, I)

    # IHS to RGB
    result = np.zeros_like(rgb)
    result[:, :, 0] = pan_float - v1 / np.sqrt(2) - v2 / np.sqrt(6)
    result[:, :, 1] = pan_float + v1 / np.sqrt(2) - v2 / np.sqrt(6)
    result[:, :, 2] = pan_float + 2 * v2 / np.sqrt(6)

    # Recombine with additional bands if present
    if ms.shape[2] > 3:
        ratio = np.where(I > 0, pan_float / (I + 1e-10), 1.0)
        extra = ms[:, :, 3:].astype(np.float64) * ratio[:, :, np.newaxis]
        result = np.concatenate([result, extra], axis=2)

    result = np.clip(result, 0, 255).astype(np.uint8)
    logger.info("IHS pansharpening completed")
    return result


def _histogram_match(source: np.ndarray, reference: np.ndarray) -> np.ndarray:
    src_sorted = np.sort(source)
    ref_sorted = np.sort(reference)
    indices = np.searchsorted(src_sorted, source)
    indices = np.clip(indices, 0, len(ref_sorted) - 1)
    return ref_sorted[indices]


def _histogram_match_2d(source: np.ndarray, reference: np.ndarray) -> np.ndarray:
    return _histogram_match(source.ravel(), reference.ravel()).reshape(source.shape)
