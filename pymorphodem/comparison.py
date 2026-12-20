"""Quantitative comparison metrics for raster datasets."""

from __future__ import annotations

from typing import Any

import numpy as np


def calculate_entropy(arr: np.ndarray) -> float:
    """Calculate Shannon entropy of a 2D float array (normalized to [0, 1])."""
    valid = arr[~np.isnan(arr)]
    if valid.size == 0:
        return 0.0
    vmin, vmax = float(np.min(valid)), float(np.max(valid))
    if vmax == vmin:
        return 0.0

    # Normalize to [0, 255] and cast to uint8
    discretized = ((valid - vmin) / (vmax - vmin) * 255.0).astype(np.uint8)
    counts = np.bincount(discretized)
    probs = counts / float(valid.size)
    probs = probs[probs > 0]
    return -float(np.sum(probs * np.log2(probs)))


def local_contrast(arr: np.ndarray) -> float:
    """Calculate mean local gradient magnitude as a proxy for contrast/detail."""
    valid = arr[~np.isnan(arr)]
    if valid.size == 0:
        return 0.0

    # Calculate standard deviation of gradient magnitude
    gy, gx = np.gradient(arr.astype(np.float32))
    grad_mag = np.sqrt(gx * gx + gy * gy)
    return float(np.nanmean(grad_mag))


def compare_rasters(
    raster1: np.ndarray,
    raster2: np.ndarray,
    name1: str = "Raster 1",
    name2: str = "Raster 2",
) -> dict[str, Any]:
    """Compare two raster arrays and return comparison metrics."""
    if raster1.shape != raster2.shape:
        raise ValueError(f"Shape mismatch: {raster1.shape} vs {raster2.shape}")

    mask = np.isnan(raster1) | np.isnan(raster2)
    r1_valid = raster1[~mask]
    r2_valid = raster2[~mask]

    if r1_valid.size == 0:
        raise ValueError("No valid overlapping pixels to compare")

    if r1_valid.std() == 0 or r2_valid.std() == 0:
        pearson = 0.0
    else:
        pearson = float(np.corrcoef(r1_valid, r2_valid)[0, 1])

    mad = float(np.mean(np.abs(r1_valid - r2_valid)))
    rmsd = float(np.sqrt(np.mean((r1_valid - r2_valid) ** 2)))

    entropy1 = calculate_entropy(raster1)
    entropy2 = calculate_entropy(raster2)
    entropy_gain = entropy2 - entropy1

    contrast1 = local_contrast(raster1)
    contrast2 = local_contrast(raster2)
    contrast_ratio = contrast2 / (contrast1 + 1e-9)

    return {
        "num_pixels": int(r1_valid.size),
        "pearson_correlation": pearson,
        "mean_absolute_difference": mad,
        "root_mean_square_difference": rmsd,
        "entropy": {
            name1: entropy1,
            name2: entropy2,
            "gain": entropy_gain,
        },
        "contrast": {
            name1: contrast1,
            name2: contrast2,
            "ratio": contrast_ratio,
        },
    }


def generate_comparison_report(
    metrics: dict[str, Any],
    name1: str = "Raster 1",
    name2: str = "Raster 2",
    path1: str | None = None,
    path2: str | None = None,
) -> str:
    """Generate a Markdown report from comparison metrics."""
    report = []
    report.append("# Quantitative geomorphometric comparison")
    report.append("")
    report.append("Comparison of a base and a second raster to measure differences and gains in detail.")
    report.append("")
    report.append("## Inputs")
    report.append(f"- **{name1}**: {path1 or 'N/A'}")
    report.append(f"- **{name2}**: {path2 or 'N/A'}")
    report.append(f"- **Valid overlapping pixels**: {metrics['num_pixels']:,}")
    report.append("")
    report.append("## Comparison metrics")
    report.append("| Metric | Value | Interpretation |")
    report.append("| --- | --- | --- |")
    report.append(f"| **Pearson correlation** | {metrics['pearson_correlation']:.4f} | 1.0 = identical, 0.0 = linearly independent |")
    report.append(f"| **Mean absolute difference (MAD)** | {metrics['mean_absolute_difference']:.4f} | Average difference per pixel |")
    report.append(f"| **Root mean square difference (RMSD)** | {metrics['root_mean_square_difference']:.4f} | Square root of the mean squared difference |")
    report.append("")
    report.append("## Detail and information")
    report.append("| Raster | Shannon entropy (bits) | Local contrast (mean gradient) |")
    report.append("| --- | --- | --- |")
    report.append(f"| **{name1}** | {metrics['entropy'][name1]:.4f} | {metrics['contrast'][name1]:.4f} |")
    report.append(f"| **{name2}** | {metrics['entropy'][name2]:.4f} | {metrics['contrast'][name2]:.4f} |")
    report.append(f"| **Difference / ratio** | Gain: {metrics['entropy']['gain']:.4f} bits | Contrast ratio: {metrics['contrast']['ratio']:.4f}x |")
    report.append("")
    report.append("### Interpretation")
    report.append("- **Shannon entropy** measures the amount of visual detail in the image. Higher values indicate more captured features and micro-relief.")
    report.append(f"- **Local contrast** measures how sharp local transitions such as edges and slopes are. A ratio above 1.0 means that {name2} emphasizes terrain detail more strongly than {name1}.")

    return "\n".join(report)
