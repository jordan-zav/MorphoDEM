"""Coverage, frontend formatting and reproducibility of the method guides."""

from html import escape
from pathlib import Path

import pytest

from pymorphodem.methods import METHODS
from pymorphodem.references import (
    METHODS_REFERENCE,
    SOURCES, _FIXED,
    citation_html,
    citation_text,
    help_url,
    method_help,
    tool_help,
)
from scripts.generate_methods_reference import render


def test_complete_reference_catalogue():
    assert len(METHODS_REFERENCE) == 75
    assert set(METHODS_REFERENCE) == set(METHODS)
    used = set()
    for method, entry in METHODS_REFERENCE.items():
        assert entry["formula_text"].strip() and entry["formula_latex"].strip()
        assert entry["original"] != entry["modern"]
        for field in ("summary", "parameters", "notes"):
            assert len(entry[field]) == 2 and all(
                value.strip() for value in entry[field]
            )
        for role in ("original", "modern"):
            key = entry[role]
            used.add(key)
            for es in (True, False):
                assert citation_html(key) in method_help(method, es)
                assert citation_text(key) in method_help(method, es, html=False)
                assert escape(entry["formula_text"]) in method_help(method, es)
    used.update(key for tool in _FIXED.values() for key in tool[:2])
    assert used == set(SOURCES)
    for ref in SOURCES.values():
        assert all(ref[k] for k in ("authors", "year", "title", "container"))
        assert {"doi", "url", "volume", "pages"} <= ref.keys()
        assert ref["doi"].startswith("10.") or ref["url"].startswith("https://")


@pytest.mark.parametrize("es", [False, True])
def test_guides_match_catalogue(es):
    text = render(es)
    file = "METHODS.es.md" if es else "METHODS.md"
    assert text == (Path(__file__).resolve().parents[1] / "docs" / file).read_text(
        encoding="utf8"
    )
    assert text.count("\n$$\n") == 2 * len(METHODS)
    for method in METHODS:
        assert f'id="{help_url(method, es).split("#")[1]}"' in text
    for key in SOURCES:
        assert f'id="ref-{key}"' in text


@pytest.mark.parametrize(
    "tool",
    [
        "mstp_rgb",
        "swath_profile",
        "relief_blend_rgb",
        "rrim_generator",
        "rrim_rgb_composer",
        "mdem_curvature",
        "mdem_tpi_twi",
        "mdem_geomorphons",
        "mdem_geomorphons_los",
        "mdem_suite_compute",
        "mdem_suite_compute_batch",
        "mdem_suite_benchmark",
        "mdem_suite_benchmark_batch",
        "run_recipe",
    ],
)
def test_fixed_tools_have_scientific_help(tool):
    for es in (True, False):
        assert help_url(tool, es).split("#")[1] in render(es)
        rendered = tool_help(tool, es)
        assert rendered.count('href="https://') >= 2
        assert ("Fórmula" if es else "Formula") in rendered
        assert ("Parámetros" if es else "Parameters") in rendered
