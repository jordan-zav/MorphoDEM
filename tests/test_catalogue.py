from pymorphodem.catalogue import CATEGORIES, CATEGORY_LABELS, CATEGORY_OF, METHOD_LABELS, method_label, methods_in
from pymorphodem.methods import METHODS


def test_every_method_has_exactly_one_category_and_a_label():
    listed = [method for _, _, methods in CATEGORIES for method in methods]
    assert sorted(listed) == sorted(METHODS)
    assert len(listed) == len(set(listed))
    assert set(METHOD_LABELS) == set(METHODS)
    assert set(CATEGORY_OF) == set(METHODS)


def test_categories_and_labels_are_unique_and_readable():
    assert len(CATEGORY_LABELS) == len(CATEGORIES)
    assert len(set(CATEGORY_LABELS.values())) == len(CATEGORIES)
    labels = [method_label(method) for method in METHODS]
    assert len(set(labels)) == len(labels)
    assert all("_" not in label and next((char for char in label if char.isalpha()), "").isupper() for label in labels)


def test_visualization_and_measurement_are_not_mixed():
    assert {"hillshade", "sky_view_factor", "positive_openness", "mstp"} <= set(methods_in("relief_visualization"))
    assert {"slope", "aspect"} <= set(methods_in("slope_aspect"))
    assert "wetness_proxy" in methods_in("hydrology")


def test_every_tool_and_group_label_has_a_spanish_translation():
    import ast
    from pathlib import Path

    source = (Path(__file__).resolve().parents[1] / "qgis_plugin" / "ui_labels.py").read_text(encoding="utf-8")
    labels = next(node.value for node in ast.parse(source).body
                  if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "SPANISH")
    spanish = {key.value for key in labels.keys if isinstance(key, ast.Constant)}
    labels = set(METHOD_LABELS.values()) | set(CATEGORY_LABELS.values())
    missing = sorted(label for label in labels if label not in spanish and label != "RRIM plus")
    assert not missing
