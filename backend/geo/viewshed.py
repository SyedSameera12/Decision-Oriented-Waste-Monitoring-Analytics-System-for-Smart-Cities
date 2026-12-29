"""SENTINEL — Viewshed / Line-of-Sight Analysis via GDAL"""
import numpy as np
from loguru import logger

def compute_viewshed(dem_path: str, observer_lat: float, observer_lon: float,
                     observer_height: float = 2.0, max_range: float = 10000.0) -> dict:
    """Compute viewshed from GDAL DEM raster."""
    try:
        from osgeo import gdal
        ds = gdal.Open(dem_path)
        if ds is None:
            return {"error": "DEM not found", "visible_pixels": 0}
        band = ds.GetRasterBand(1)
        gt = ds.GetGeoTransform()
        col = int((observer_lon - gt[0]) / gt[1])
        row = int((observer_lat - gt[3]) / gt[5])
        viewshed_ds = gdal.ViewshedGenerate(
            band, "MEM", "", col, row, observer_height,
            max_range, 0, 0, 0, 0, 0, 0,
            gdal.GVM_Edge, 0
        )
        if viewshed_ds:
            vs_array = viewshed_ds.ReadAsArray()
            visible = int(np.sum(vs_array > 0))
            return {"visible_pixels": visible, "total_pixels": int(vs_array.size),
                    "coverage_pct": round(visible / vs_array.size * 100, 2)}
        return {"visible_pixels": 0, "error": "Viewshed computation failed"}
    except Exception as e:
        logger.warning(f"Viewshed computation failed: {e}")
        return {"visible_pixels": 0, "error": str(e)}
