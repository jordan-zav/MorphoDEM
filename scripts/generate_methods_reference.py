"""Regenerate both method guides from the shared scientific catalogue."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pymorphodem.core.geomorphons import FORM_TABLE  # noqa: E402
from pymorphodem.catalogue import CATEGORIES, TOOLS_GROUP, method_label  # noqa: E402
from pymorphodem.methods import METHODS  # noqa: E402
from pymorphodem.references import (  # noqa: E402
    _FIXED,
    _SETS,
    METHODS_REFERENCE,
    SOURCES,
    TOOL_LABELS,
    citation_text,
    hydrology_guidance,
    short_citation,
    tool_help,
)


def render(es=False):
    """Build a complete Markdown document in catalogue order."""

    def tr(en, spanish):
        return spanish if es else en

    lines = [
        tr("# MorphoDEM terrain methods", "# Métodos de terreno de MorphoDEM"),
        tr("[Español](METHODS.es.md)", "[English](METHODS.md)"),
        tr(
            f"The seven Workbench groups contain {len(METHODS)} single-band methods. Processing offers {len(METHODS) + len(TOOL_LABELS)} tools including MSTP RGB and **",
            f"Los siete grupos del panel reúnen {len(METHODS)} métodos monobanda. Processing ofrece {len(METHODS) + len(TOOL_LABELS)} herramientas, entre ellas MSTP RGB y **",
        )
        + TOOLS_GROUP[1]
        + tr(
            "** for runs, recipes and timing.",
            "** para ejecuciones, recetas y tiempos.",
        ),
        tr(
            "Each card describes the [Python implementation](../pymorphodem/api.py). The first source identifies the original method or its basis. The second provides an implementation, a review or a related component. The stated formulas and conventions determine the MorphoDEM result.",
            "Cada ficha describe la [implementación en Python](../pymorphodem/api.py). La primera fuente identifica el método original o su base. La segunda aporta una implementación, revisión o componente relacionado. Las fórmulas y convenciones indicadas determinan el resultado de MorphoDEM.",
        ),
        tr(
            "Here z is elevation, d is horizontal distance and L denotes length. Raster axes increase east and south. Physical calculations use a projected grid with compatible horizontal and vertical units. The API rounds even focal window widths up to the next odd integer. The Perona–Malik window counts diffusion iterations. Defaults may differ across interfaces.",
            "z es la cota, d la distancia horizontal y L una longitud. Los ejes del ráster crecen hacia el este y el sur. Los cálculos físicos usan una malla proyectada con unidades horizontales y verticales compatibles. La API eleva los anchos pares de ventanas focales al siguiente impar. La ventana de Perona–Malik cuenta iteraciones de difusión. Los valores iniciales pueden variar entre interfaces.",
        ),
        " · ".join(
            f"[{label}](#group-{i})" for i, (_, label, _) in enumerate(CATEGORIES, 1)
        ),
    ]
    for i, (group, label, methods) in enumerate(CATEGORIES, 1):
        lines.extend([f'<a id="group-{i}"></a>', "## " + label])
        if group == "hydrology":
            lines.append(hydrology_guidance(es, style="markdown"))
        for key in methods:
            entry = METHODS_REFERENCE[key]
            source = {
                "rrim": "rrim",
                "hydrology": "hydrology",
                "landforms": "geomorphons",
            }.get(group, "terrain")
            if key in {
                "local_dominance",
                "hillshade_pca",
                "anisotropic_svf",
                "vat",
                "msrm",
            }:
                source = "rvt"
            if key in {"mstp", "slrm", "lrm_hesse"}:
                source = "local_models"
            if key in METHODS[53:58]:
                source = "morphology"
            if key in {"structural_coherence", "structural_orientation", "unsphericity_curvature",
                       "difference_curvature", "rotor", "maximal_curvature", "minimal_curvature"}:
                source = "structure_florinsky"
            if key in {"terrain_texture", "iwahashi_pike", "jenness_surface_area"}:
                source = "surface_morphology"
            if key in {"mdow_hillshade", "cast_shadow"}:
                source = "solar_relief"
            if key in {"dem_smoothing_pm", "surface_convexity", "wind_exposition"}:
                source = "wave3_relief"
            if key == "wetness_proxy":
                source = "terrain"

            def cite(role, item=entry):
                k = item[role]
                return f"[{short_citation(k)}](#ref-{k})"

            lines.extend(
                [
                    f'<a id="{key.replace("_", "-")}"></a>',
                    "### " + method_label(key),
                    entry["summary"][es],
                    "$$\n" + entry["formula_latex"] + "\n$$",
                    tr("**Parameters and units.** ", "**Parámetros y unidades.** ")
                    + entry["parameters"][es],
                    entry["notes"][es],
                    tr("**Original or basis** ", "**Origen o base** ")
                    + cite("original")
                    + " · "
                    + tr(
                        "**Implementation or context** ",
                        "**Implementación o contexto** ",
                    )
                    + cite("modern")
                    + " · "
                    + f"[{tr('Source', 'Código')}](../pymorphodem/core/{source}.py)",
                ]
            )
            if key == "geomorphons":
                lines.extend(
                    [
                        tr(
                            "Rows count negative signs and columns count positive signs. A dash indicates an impossible combination.",
                            "Las filas cuentan signos negativos y las columnas signos positivos. Un guion indica una combinación imposible.",
                        ),
                        "| − / + | "
                        + " | ".join(map(str, range(9)))
                        + " |\n"
                        + "| --- " * 10
                        + "|\n"
                        + "\n".join(
                            f"| {n} | " + " | ".join(str(v or "–") for v in row) + " |"
                            for n, row in enumerate(FORM_TABLE)
                        ),
                    ]
                )
    lines.append(tr("## Fixed Processing tools", "## Herramientas fijas de Processing"))
    for tool, name in TOOL_LABELS.items():
        lines.extend([f'<a id="{tool.replace("_", "-")}"></a>', f"#### {name}"])
        if tool in _SETS:
            intro = tool_help(tool, es, overview=True)
            if intro:
                lines.append(intro)
            lines.append(
                " · ".join(
                    f"[{method_label(m)}](#{m.replace('_', '-')})" for m in _SETS[tool]
                )
            )
        elif tool in _FIXED:
            a, b, summary, formula, params = _FIXED[tool]
            lines.extend(
                [
                    summary[es],
                    formula.replace("<", "&lt;"),
                    params[es],
                    " · ".join(f"[{short_citation(k)}](#ref-{k})" for k in (a, b)),
                ]
            )
        else:
            lines.append(tool_help(tool, es, overview=True))
            lines.append(
                tr(
                    "Method sources appear in the cards above.",
                    "Las fuentes de cada método figuran en las fichas anteriores.",
                )
            )
    lines.append(tr("## Bibliography", "## Bibliografía"))
    for k in sorted(SOURCES, key=short_citation):
        body, url = citation_text(k).rsplit(" ", 1)
        link = (
            "DOI " + SOURCES[k]["doi"] if SOURCES[k]["doi"] else tr("Source", "Fuente")
        )
        lines.extend([f'<a id="ref-{k}"></a>', f"{body} [{link}](<{url}>)"])
    return "\n\n".join(lines) + "\n"


if __name__ == "__main__":
    for spanish, filename in enumerate(("METHODS.md", "METHODS.es.md")):
        (ROOT / "docs" / filename).write_text(
            render(bool(spanish)), encoding="utf-8", newline="\n"
        )
