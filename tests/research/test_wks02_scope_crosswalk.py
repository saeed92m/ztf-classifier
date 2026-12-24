import json
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
CROSSWALK_PATH = (
    REPO_ROOT / "configs" / "labels" / "preview6_scope_source_crosswalk.json"
)

EXPECTED_SOURCE_LABELS = {
    "AGN",
    "BL Her",
    "Beta Lyr",
    "CV",
    "Cepheid",
    "Cepheid type-II",
    "Delta Scu",
    "EA",
    "EB",
    "EW",
    "F",
    "LPV",
    "Mira",
    "O",
    "OSARG",
    "RR Lyrae",
    "RR Lyrae Blazhko",
    "RR Lyrae ab",
    "RR Lyrae c",
    "RR Lyrae d",
    "RS CVn",
    "RV Tau",
    "Redback pulsar",
    "SRV",
    "W UMa",
    "W Virginis",
    "YSO",
    "binary star",
    "blend",
    "bogus",
    "bright star",
    "ccd artifact",
    "compact binary",
    "detached eclipsing MS-MS",
    "dipping",
    "double period",
    "eclipsing",
    "eclipsing WD+dM (NN Ser)",
    "eclipsing sdB+dM (HW Vir)",
    "ellipsoidal",
    "extended",
    "flaring",
    "half period",
    "irregular",
    "long timescale",
    "multi periodic",
    "non-variable",
    "periodic",
    "pulsator",
    "sawtooth",
    "sinusoidal",
    "variable",
    "wrong period",
}

EXPECTED_TARGET_ORDER = [
    "SNIa",
    "SNIbc",
    "SNII",
    "SLSN",
    "QSO",
    "AGN",
    "Blazar",
    "CV/Nova",
    "YSO",
    "LPV",
    "E",
    "DSCT",
    "RRL",
    "CEP",
    "Periodic-Other",
]

ALLOWED_MAPPING_STATUSES = {
    "EXACT",
    "BROADER_THAN_TARGET",
    "NARROWER_THAN_TARGET",
    "AMBIGUOUS",
    "INCOMPATIBLE",
    "UNMAPPED",
}


def load_crosswalk():
    return json.loads(CROSSWALK_PATH.read_text(encoding="utf-8"))


def test_crosswalk_covers_every_pinned_scope_label_once():
    crosswalk = load_crosswalk()
    entries = crosswalk["entries"]
    labels = [entry["source_label"] for entry in entries]

    assert crosswalk["source_label_count"] == 53
    assert len(entries) == 53
    assert len(labels) == len(set(labels))
    assert set(labels) == EXPECTED_SOURCE_LABELS


def test_crosswalk_preserves_frozen_target_taxonomy():
    crosswalk = load_crosswalk()

    assert crosswalk["target"]["class_order"] == EXPECTED_TARGET_ORDER
    target_classes = set(EXPECTED_TARGET_ORDER)
    for entry in crosswalk["entries"]:
        assert set(entry["target_classes"]).issubset(target_classes)


def test_draft_crosswalk_does_not_authorize_training_or_evaluation():
    crosswalk = load_crosswalk()

    assert crosswalk["status"] == "DRAFT_NEEDS_ASTROPHYSICS_REVIEW"
    assert crosswalk["gates"]["training_approval"] == "NOT_GRANTED"
    assert crosswalk["gates"]["independent_evaluation_approval"] == "NOT_GRANTED"
    assert all(entry["use_as_project_target"] is False for entry in crosswalk["entries"])
    assert all(entry["requires_astrophysics_review"] is True for entry in crosswalk["entries"])


def test_phenomenological_labels_are_not_direct_astrophysical_classes():
    crosswalk = load_crosswalk()
    for entry in crosswalk["entries"]:
        if entry["source_taxonomy_branch"] == "phenomenological":
            assert entry["mapping_status"] not in {
                "EXACT",
                "NARROWER_THAN_TARGET",
            }


def test_ambiguous_eclipsing_morphology_is_not_training_eligible():
    crosswalk = load_crosswalk()
    entries = {entry["source_label"]: entry for entry in crosswalk["entries"]}

    for label in ("EA", "EB", "EW", "eclipsing"):
        assert entries[label]["mapping_status"] == "AMBIGUOUS"
        assert entries[label]["target_classes"] == ["E"]
        assert entries[label]["use_as_project_target"] is False


def test_broad_labels_do_not_get_forced_into_specific_target_classes():
    crosswalk = load_crosswalk()
    entries = {entry["source_label"]: entry for entry in crosswalk["entries"]}

    for label in ("variable", "non-variable", "periodic", "binary star", "compact binary", "pulsator"):
        assert entries[label]["mapping_status"] == "UNMAPPED"
        assert entries[label]["target_classes"] == []

    assert entries["AGN"]["target_classes"] == ["AGN"]
    assert entries["CV"]["target_classes"] == ["CV/Nova"]
    assert "QSO" not in entries["AGN"]["target_classes"]
    assert "Blazar" not in entries["AGN"]["target_classes"]
