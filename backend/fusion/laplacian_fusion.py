"""
SENTINEL — Laplacian Pyramid Fusion
Multi-scale pyramid with local-energy selection for multi-focus/temporal fusion.
"""
import numpy as np
import cv2
from loguru import logger


def laplacian_fusion(images: list, levels: int = 5, window_size: int = 5) -> np.ndarray:
    """
    Fuse multiple images using Laplacian pyramid with local energy selection.
    Args:
        images: List of images to fuse (same dimensions)
        levels: Pyramid decomposition levels
        window_size: Local energy computation window
    Returns:
        Fused image
    """
    if len(images) < 2:
        return images[0] if images else np.zeros((100, 100), dtype=np.uint8)

    # Convert all to float64 grayscale
    processed = []
    for img in images:
        if len(img.shape) == 3:
            processed.append(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float64))
        else:
            processed.append(img.astype(np.float64))

    # Ensure same size
    h = min(img.shape[0] for img in processed)
    w = min(img.shape[1] for img in processed)
    processed = [img[:h, :w] for img in processed]

    # Build Laplacian pyramids
    pyramids = [_build_laplacian_pyramid(img, levels) for img in processed]

    # Fuse at each level
    fused_pyramid = []
    for level in range(levels):
        level_images = [p[level] for p in pyramids]
        fused_level = _fuse_level(level_images, window_size)
        fused_pyramid.append(fused_level)

    # Reconstruct from fused pyramid
    result = _reconstruct_from_pyramid(fused_pyramid)
    result = np.clip(result, 0, 255).astype(np.uint8)

    logger.info(f"Laplacian pyramid fusion completed: {len(images)} images, {levels} levels")
    return result


def _build_laplacian_pyramid(image: np.ndarray, levels: int) -> list:
    pyramid = []
    current = image.copy()
    for i in range(levels - 1):
        down = cv2.pyrDown(current)
        up = cv2.pyrUp(down, dstsize=(current.shape[1], current.shape[0]))
        laplacian = current - up
        pyramid.append(laplacian)
        current = down
    pyramid.append(current)  # Lowest resolution (Gaussian)
    return pyramid


def _fuse_level(level_images: list, window_size: int) -> np.ndarray:
    """Fuse images at a single pyramid level using local energy selection."""
    energies = []
    kernel = np.ones((window_size, window_size), dtype=np.float64)

    for img in level_images:
        # Local energy = sum of squared values in neighborhood
        energy = cv2.filter2D(img ** 2, -1, kernel)
        energies.append(energy)

    # Select pixel from image with highest local energy
    energy_stack = np.stack(energies, axis=-1)
    best_idx = np.argmax(energy_stack, axis=-1)

    image_stack = np.stack(level_images, axis=-1)
    h, w = best_idx.shape
    rows, cols = np.meshgrid(np.arange(h), np.arange(w), indexing='ij')
    fused = image_stack[rows, cols, best_idx]

    return fused


def _reconstruct_from_pyramid(pyramid: list) -> np.ndarray:
    current = pyramid[-1]
    for i in range(len(pyramid) - 2, -1, -1):
        up = cv2.pyrUp(current, dstsize=(pyramid[i].shape[1], pyramid[i].shape[0]))
        current = up + pyramid[i]
    return current
