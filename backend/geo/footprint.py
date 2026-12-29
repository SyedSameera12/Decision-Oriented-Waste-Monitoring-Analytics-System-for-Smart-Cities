"""SENTINEL — Sensor Footprint Computation"""
import numpy as np

def compute_footprint(lat: float, lon: float, altitude: float,
                      heading: float, fov_h: float, fov_v: float) -> list:
    """Compute sensor footprint polygon from platform state and FOV."""
    half_h = np.radians(fov_h / 2)
    half_v = np.radians(fov_v / 2)
    heading_rad = np.radians(heading)
    ground_half_w = altitude * np.tan(half_h)
    ground_half_h = altitude * np.tan(half_v)
    m_per_deg_lat = 111320.0
    m_per_deg_lon = 111320.0 * np.cos(np.radians(lat))

    corners_m = [
        (-ground_half_w, ground_half_h),
        (ground_half_w, ground_half_h),
        (ground_half_w, -ground_half_h),
        (-ground_half_w, -ground_half_h),
    ]

    cos_h, sin_h = np.cos(heading_rad), np.sin(heading_rad)
    polygon = []
    for dx, dy in corners_m:
        rx = dx * cos_h - dy * sin_h
        ry = dx * sin_h + dy * cos_h
        corner_lon = lon + rx / m_per_deg_lon
        corner_lat = lat + ry / m_per_deg_lat
        polygon.append([corner_lon, corner_lat])
    polygon.append(polygon[0])  # Close polygon
    return polygon

def compute_gsd(altitude: float, focal_length_mm: float, pixel_size_um: float) -> float:
    """Ground Sample Distance in meters."""
    return (altitude * pixel_size_um * 1e-6) / (focal_length_mm * 1e-3)
