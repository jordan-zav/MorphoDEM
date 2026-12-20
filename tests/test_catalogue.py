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
    assert all("_" not in label and label[0].isupper() for label in labels)


def test_visualization_and_measurement_are_not_mixed():
    assert {"hillshade", "sky_view_factor", "positive_openness", "mstp"} <= set(methods_in("relief_visualization"))
    assert {"slope", "aspect"} <= set(methods_in("slope_aspect"))
    assert "wetness_proxy" in methods_in("hydrology")
