from fastapi.testclient import TestClient

from ztf_classifier.api.app import create_app


def test_dr24_feature_markdown_report_separates_raw_and_feature_provenance() -> None:
    client = TestClient(create_app())
    response = client.get("/workbench/app.js")

    assert response.status_code == 200
    script = response.text
    assert "ztf-dr24-feature-report-v2" in script
    assert "## Data handling scopes" in script
    assert "Raw acquisition: all source epochs remain preserved." in script
    assert (
        "Feature extraction: the selected quality policy is applied to a working copy."
        in script
    )
    assert "Feature quality definition:" in script
    assert "Feature epochs selected:" in script
    assert "raw_acquisition_provenance:" in script
    assert "feature_analysis_provenance:" in script
    assert "execution_environment:" in script
    assert "## Execution environment" in script
    assert (
        "The feature-output SHA-256 is an exact serialization hash." in script
    )
    assert (
        "The JSON separates raw acquisition provenance, feature-analysis diagnostics "
        "and execution environment." in script
    )
