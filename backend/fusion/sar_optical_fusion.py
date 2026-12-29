"""
SENTINEL — SAR-Optical DCT Fusion
CFOG cross-modal registration + DCT frequency-domain injection.
"""
import numpy as np
import cv2
from loguru import logger


def sar_optical_fusion(sar_image: np.ndarray, optical_image: np.ndarray,
                       block_size: int = 8, injection_ratio: float = 0.3) -> np.ndarray:
    """
    Fuse SAR amplitude with optical using DCT-based frequency injection.
    """
    if len(optical_image.shape) == 3:
        opt_gray = cv2.cvtColor(optical_image, cv2.COLOR_BGR2GRAY).astype(np.float64)
    else:
        opt_gray = optical_image.astype(np.float64)

    sar_gray = sar_image.astype(np.float64)
    h = min(opt_gray.shape[0], sar_gray.shape[0])
    w = min(opt_gray.shape[1], sar_gray.shape[1])
    h = (h // block_size) * block_size
    w = (w // block_size) * block_size
    opt_gray = opt_gray[:h, :w]
    sar_gray = sar_gray[:h, :w]

    fused = np.zeros_like(opt_gray)
    for i in range(0, h, block_size):
        for j in range(0, w, block_size):
            opt_block = opt_gray[i:i+block_size, j:j+block_size]
            sar_block = sar_gray[i:i+block_size, j:j+block_size]
            opt_dct = cv2.dct(opt_block)
            sar_dct = cv2.dct(sar_block)
            fused_dct = opt_dct + injection_ratio * sar_dct
            fused_block = cv2.idct(fused_dct)
            fused[i:i+block_size, j:j+block_size] = fused_block

    fused = np.clip(fused, 0, 255).astype(np.uint8)
    logger.info(f"SAR-optical DCT fusion completed: block={block_size}, ratio={injection_ratio}")
    return fused
