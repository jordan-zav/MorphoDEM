"""Helpers to import MorphoDEM suite modules from QGIS plugin context."""

from __future__ import annotations

from pathlib import Path
import sys


def ensure_suite_importable() -> None:
    """Ensure `pymorphodem` can be imported when plugin runs from source tree."""
    plugin_dir = Path(__file__).resolve().parent
    vendor_dir = plugin_dir / "vendor"
    if (vendor_dir / "pymorphodem" / "api.py").is_file() and str(vendor_dir) not in sys.path:
        sys.path.insert(0, str(vendor_dir))
    try:
        import pymorphodem  # noqa: F401
        return
    except ImportError:
        repo_root = plugin_dir.parent
        repo_root_str = str(repo_root)
        if repo_root_str not in sys.path:
            sys.path.insert(0, repo_root_str)


def spanish_help():
    """Follow the active QGIS translation."""
    from qgis.core import QgsApplication

    return QgsApplication.locale().lower().startswith("es")


def processing_help(algorithm, *, url=False):
    """Load bundled references even when a fixed tool is used directly."""
    ensure_suite_importable()
    from pymorphodem.references import help_url, method_help, tool_help

    method = getattr(algorithm, "method_id", None)
    es = spanish_help()
    if url:
        return help_url(method or algorithm.name(), es)
    return method_help(method, es) if method else tool_help(algorithm.name(), es)
