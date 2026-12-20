"""Static checks of the classic RRIM generator defaults (no QGIS needed)."""

import ast
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "qgis_plugin" / "rrim_algorithm.py"


def _boolean_parameter_default(name):
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and getattr(node.func, "id", None) == "QgsProcessingParameterBoolean"
                and node.args and isinstance(node.args[0], ast.Attribute) and node.args[0].attr == name):
            for keyword in node.keywords:
                if keyword.arg == "defaultValue":
                    return ast.literal_eval(keyword.value)
    raise AssertionError(f"Boolean parameter {name} not found")


def test_normalized_rrim_layers_are_created_by_default():
    # The normalized slope and differential openness are the published RRIM display layers.
    assert _boolean_parameter_default("AUTO_NORMALIZE") is True
