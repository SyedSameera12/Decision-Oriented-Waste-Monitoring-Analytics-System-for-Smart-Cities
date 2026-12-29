"""
SENTINEL — Wavelet-Based Image Fusion (DWT)
Daubechies-4 wavelet decomposition with max-abs detail coefficient selection.
Optimized for visible-infrared fusion.
"""
import numpy as np
import cv2
import pywt
from loguru import logger


def wavelet_fusion(img_visible: np.ndarray, img_infrared: np.ndarray,
                   wavelet: str = "db4", levels: int = 3,
                   fusion_rule: str = "max_abs") -> np.ndarray:
    """
    Fuse visible and infrared images using DWT.
    Args:
        img_visible: Visible-band image (grayscale or BGR)
        img_infrared: Infrared image (grayscale)
        wavelet: Wavelet type (db4, db2, haar, sym4)
        levels: Decomposition levels (1-5)
        fusion_rule: max_abs | average | weighted
    Returns:
        Fused image as numpy array
    """
    # Convert to grayscale float64
    if len(img_visible.shape) == 3:
        vis_gray = cv2.cvtColor(img_visible, cv2.COLOR_BGR2GRAY).astype(np.float64)
    else:
        vis_gray = img_visible.astype(np.float64)

    ir_gray = img_infrared.astype(np.float64)

    # Ensure same dimensions
    h = min(vis_gray.shape[0], ir_gray.shape[0])
    w = min(vis_gray.shape[1], ir_gray.shape[1])
    # Pad to power of 2 for clean DWT
    h_pad = int(2 ** np.ceil(np.log2(h)))
    w_pad = int(2 ** np.ceil(np.log2(w)))

    vis_padded = np.zeros((h_pad, w_pad), dtype=np.float64)
    ir_padded = np.zeros((h_pad, w_pad), dtype=np.float64)
    vis_padded[:h, :w] = vis_gray[:h, :w]
    ir_padded[:h, :w] = ir_gray[:h, :w]

    # DWT decomposition
    vis_coeffs = pywt.wavedec2(vis_padded, wavelet, level=levels)
    ir_coeffs = pywt.wavedec2(ir_padded, wavelet, level=levels)

    # Fuse coefficients
    fused_coeffs = []

    # Approximation coefficients — average
    fused_approx = (vis_coeffs[0] + ir_coeffs[0]) / 2.0
    fused_coeffs.append(fused_approx)

    # Detail coefficients — apply fusion rule
    for level in range(1, levels + 1):
        vis_details = vis_coeffs[level]  # (cH, cV, cD)
        ir_details = ir_coeffs[level]

        fused_details = []
        for vis_d, ir_d in zip(vis_details, ir_details):
            if fusion_rule == "max_abs":
                mask = np.abs(vis_d) >= np.abs(ir_d)
                fused = np.where(mask, vis_d, ir_d)
            elif fusion_rule == "average":
                fused = (vis_d + ir_d) / 2.0
            elif fusion_rule == "weighted":
                # Energy-based weights
                vis_energy = np.sum(vis_d ** 2)
                ir_energy = np.sum(ir_d ** 2)
                total = vis_energy + ir_energy + 1e-10
                fused = (vis_energy / total) * vis_d + (ir_energy / total) * ir_d
            else:
                fused = np.where(np.abs(vis_d) >= np.abs(ir_d), vis_d, ir_d)
            fused_details.append(fused)

        fused_coeffs.append(tuple(fused_details))

    # Inverse DWT reconstruction
    fused_image = pywt.waverec2(fused_coeffs, wavelet)

    # Crop to original size and normalize
    fused_image = fused_image[:h, :w]
    fused_image = np.clip(fused_image, 0, 255).astype(np.uint8)

    logger.info(f"Wavelet fusion completed: {wavelet}, {levels} levels, rule={fusion_rule}")
    return fused_image


def multi_channel_wavelet_fusion(img_visible: np.ndarray, img_infrared: np.ndarray,
                                  wavelet: str = "db4", levels: int = 3) -> np.ndarray:
    """Fuse color visible with IR, preserving color information via IHS transform."""
    if len(img_visible.shape) != 3:
        return wavelet_fusion(img_visible, img_infrared, wavelet, levels)

    # Convert to HSV
    hsv = cv2.cvtColor(img_visible, cv2.COLOR_BGR2HSV).astype(np.float64)

    # Fuse the intensity (V) channel with IR
    fused_v = wavelet_fusion(hsv[:, :, 2].astype(np.uint8), img_infrared, wavelet, levels)

    # Replace V channel
    hsv[:, :, 2] = fused_v.astype(np.float64)
    result = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

    return result
