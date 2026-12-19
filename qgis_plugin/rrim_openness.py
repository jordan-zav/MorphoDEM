"""
Internal openness calculation utilities for QGIS-RRIM.
"""

import math

import numpy as np
from osgeo import gdal
from .rrim_raster import atomic_raster_output, check_canceled, check_raster_write, require_north_up


def _direction_offsets(radius, num_directions, pixel_width, pixel_height):
    for index in range(num_directions):
        angle = (2.0 * math.pi * index) / num_directions
        offsets = []
        seen = set()

        for step in range(1, radius + 1):
            dx = int(round(math.cos(angle) * step))
            dy = int(round(math.sin(angle) * step))
            if dx == 0 and dy == 0:
                continue
            if (dy, dx) in seen:
                continue

            seen.add((dy, dx))
            distance = math.hypot(dx * pixel_width, dy * pixel_height)
            if distance == 0:
                continue

            offsets.append((dy, dx, distance))

        if offsets:
            yield offsets


def _shift_array(array, dy, dx):
    shifted = np.full(array.shape, np.nan, dtype=np.float64)

    src_row_start = max(0, -dy)
    src_row_end = array.shape[0] - max(0, dy)
    src_col_start = max(0, -dx)
    src_col_end = array.shape[1] - max(0, dx)

    if src_row_start >= src_row_end or src_col_start >= src_col_end:
        return shifted

    dst_row_start = max(0, dy)
    dst_row_end = dst_row_start + (src_row_end - src_row_start)
    dst_col_start = max(0, dx)
    dst_col_end = dst_col_start + (src_col_end - src_col_start)

    shifted[dst_row_start:dst_row_end, dst_col_start:dst_col_end] = array[src_row_start:src_row_end, src_col_start:src_col_end]
    return shifted


def _calculate_openness(dem_array, radius, num_directions, pixel_width, pixel_height, feedback=None):
    directions = list(_direction_offsets(radius, num_directions, pixel_width, pixel_height))
    openness_sum = np.zeros(dem_array.shape, dtype=np.float64)
    direction_count = np.zeros(dem_array.shape, dtype=np.uint16)

    total_directions = max(len(directions), 1)

    for direction_index, offsets in enumerate(directions, start=1):
        check_canceled(feedback)
        max_horizon = np.full(dem_array.shape, -np.inf, dtype=np.float64)
        valid_samples = np.zeros(dem_array.shape, dtype=bool)

        for dy, dx, distance in offsets:
            shifted = _shift_array(dem_array, dy, dx)
            sample_mask = ~np.isnan(shifted)
            if not sample_mask.any():
                continue

            horizon_angle = np.degrees(np.arctan((shifted - dem_array) / distance))
            max_horizon = np.where(sample_mask, np.maximum(max_horizon, horizon_angle), max_horizon)
            valid_samples |= sample_mask

        if valid_samples.any():
            openness_sum = np.where(valid_samples, openness_sum + (90.0 - max_horizon), openness_sum)
            direction_count += valid_samples.astype(np.uint16)

        if feedback is not None:
            feedback.setProgress(int(direction_index * 100 / total_directions))

    openness = np.full(dem_array.shape, np.nan, dtype=np.float32)
    valid_cells = direction_count > 0
    openness[valid_cells] = (openness_sum[valid_cells] / direction_count[valid_cells]).astype(np.float32)
    return openness


def compute_openness_raster(input_path, output_path, radius=10, num_directions=16, invert=False, feedback=None, block_size=512):
    """Windowed evaluation with true-edge halos; preserves the original sampling."""
    if not all(isinstance(v, int) and v > 0 for v in (radius, num_directions, block_size)):
        raise ValueError("Radius, directions and block size must be positive integers")
    check_canceled(feedback)
    require_north_up(input_path)
    dataset = gdal.Open(input_path, gdal.GA_ReadOnly)
    if dataset is None:
        raise RuntimeError(f"Could not open DEM: {input_path}")

    band = dataset.GetRasterBand(1)
    nodata_value = band.GetNoDataValue()

    geotransform = dataset.GetGeoTransform()
    pixel_width = abs(geotransform[1]) if geotransform else 1.0
    pixel_height = abs(geotransform[5]) if geotransform and geotransform[5] != 0 else pixel_width

    width, height = dataset.RasterXSize, dataset.RasterYSize
    inputs = [input_path, *(dataset.GetFileList() or [])]
    with atomic_raster_output(output_path, inputs, feedback) as temporary:
        output = out_band = None
        try:
            output = gdal.GetDriverByName("GTiff").Create(
                temporary, width, height, 1, gdal.GDT_Float32,
                options=["COMPRESS=LZW", "TILED=YES", "BIGTIFF=IF_SAFER"],
            )
            if output is None:
                raise RuntimeError(f"Could not create openness raster: {output_path}")
            check_raster_write(output.SetGeoTransform(geotransform), "write openness grid")
            check_raster_write(output.SetProjection(dataset.GetProjection()), "write openness CRS")
            out_band = output.GetRasterBand(1)
            out_band.SetNoDataValue(np.nan)
            for y in range(0, height, block_size):
                for x in range(0, width, block_size):
                    check_canceled(feedback)
                    cols, rows = min(block_size, width-x), min(block_size, height-y)
                    left, top = max(0, x-radius), max(0, y-radius)
                    right, bottom = min(width, x+cols+radius), min(height, y+rows+radius)
                    args = (left, top, right-left, bottom-top)
                    array = band.ReadAsArray(*args).astype(np.float64)
                    valid = (band.GetMaskBand().ReadAsArray(*args) != 0) & np.isfinite(array)
                    if nodata_value is not None:
                        valid &= array != nodata_value
                    array[~valid] = np.nan
                    if invert:
                        array *= -1
                    result = _calculate_openness(array, radius, num_directions, pixel_width, pixel_height, feedback)
                    tile = result[y-top:y-top+rows, x-left:x-left+cols]
                    check_raster_write(out_band.WriteArray(tile, x, y), "write openness block")
            check_raster_write(output.FlushCache(), "flush openness")
        finally:
            out_band = output = None
    return output_path
