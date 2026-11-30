from geographic_intelligence import build_geography_figure, load_geography_catalog


def test_geographic_catalog_has_expected_layers_and_records():
    catalog = load_geography_catalog()
    assert catalog["metadata"]["feature_count"] == len(catalog["features"])
    layers = {feature["layer"] for feature in catalog["features"]}
    assert {"rivers", "lakes", "deserts", "parks", "hydropower_projects", "solar_projects"} <= layers


def test_geography_figure_renders_catalogue_features():
    catalog = load_geography_catalog()
    figure = build_geography_figure(catalog["features"])
    assert len(figure.data) > 0
    assert figure.layout.geo.lataxis.range == (23, 38)


def test_streamlit_navigation_includes_geographic_portal():
    source = open("app.py", encoding="utf-8").read()
    assert '"🌐 Geographic Intelligence Portal"' in source
    assert "render_geographic_intelligence_page()" in source
