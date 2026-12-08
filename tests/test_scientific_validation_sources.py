from ztf_classifier.validation.sources import SOURCES, get_source, source_ids


def test_source_registry_contains_current_phase_alpha_sources():
    assert source_ids() == (
        "star_embed_ztf_40k",
        "leaves_dr1",
        "ztf_dr24_source_subset",
        "gaia_dr4_astrometry",
        "alerce_reference",
    )


def test_reference_system_is_not_ground_truth():
    source = get_source("alerce_reference")
    assert source.provenance_role == "reference_system"
    assert source.immutable_evidence_required is True
    assert source.license_name.startswith("No explicit dataset licence")


def test_dr24_is_raw_observation_source_not_label_source():
    source = get_source("ztf_dr24_source_subset")
    assert source.provenance_role == "raw_observations"
    assert "source-native DR24 light curves" in source.acquisition
    assert "official ZTF acknowledgement" in source.allowed_use


def test_star_embed_labels_are_catalogue_labels_not_ground_truth():
    source = get_source("star_embed_ztf_40k")
    assert source.provenance_role == "catalogue_labels"
    assert source.license_name == "MIT (publisher dataset-card declaration)"
    assert "Non-commercial research" in source.allowed_use
    assert "DR23" in source.rights_notes and "DR14" in source.rights_notes


def test_leaves_noncommercial_use_and_component_rights_are_explicit():
    source = get_source("leaves_dr1")
    assert source.provenance_role == "catalogue_labels"
    assert "CC BY 4.0" in source.license_name
    assert "CC BY-NC 3.0 IGO" in source.license_name
    assert "Non-commercial research" in source.allowed_use


def test_gaia_dr4_is_astrometric_evidence_with_attribution():
    source = get_source("gaia_dr4_astrometry")
    assert source.provenance_role == "identity_evidence"
    assert "open and free" in source.license_name
    assert "ESA/Gaia/DPAC" in source.attribution


def test_every_source_has_explicit_acquisition_and_terms_contract():
    assert len(SOURCES) == 5
    for source in SOURCES:
        assert source.url.startswith("https://")
        assert source.version
        assert source.acquisition
        assert source.license_name
        assert source.terms_url.startswith("https://")
        assert source.allowed_use
        assert source.attribution
