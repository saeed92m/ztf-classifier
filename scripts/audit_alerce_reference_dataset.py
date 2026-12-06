#!/usr/bin/env python3
"""Audit the frozen ALeRCE labelled-set CSV without extracting or retaining raw data.

The report is diagnostic. It does not promote ALeRCE labels to independent
ground truth and does not approve model training by itself.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import tarfile
from decimal import Decimal, InvalidOperation
from collections import Counter, defaultdict
from pathlib import Path
from typing import BinaryIO, Iterable

EXPECTED_MEMBERS = {
    "labeled_set_lc_classifier_SanchezSaez_2020.csv",
    "features_for_lc_classifier_20200609.csv",
    "ALeRCE_lc_classifier_outputs_ZTF_unlabeled_set_20200609.csv",
}
ARCHIVE_MD5 = "f0c8c47fb530613718a3cf0c4678a3e4"
OBJECT_ID_COLUMN = "oid"
LABEL_COLUMN_CANDIDATES = ("classALeRCE", "class")
IDENTITY_SAMPLE_SEED = "20261202"
IDENTITY_SAMPLE_SIZE = 100
IDENTITY_SAMPLE_PER_CLASS = 6


def _build_identity_sample(
    candidates_by_class: dict[str, list[dict]],
    *,
    valid_coordinate_rows: int,
    invalid_coordinate_rows: int,
    invalid_coordinates_by_class: dict[str, int],
    missing_columns: list[str] | None = None,
) -> dict:
    """Build a deterministic, class-stratified sample for positional review."""
    missing = sorted(missing_columns or [])
    if missing:
        return {
            "status": "NOT_POSSIBLE",
            "reason": "Required source-coordinate/provenance columns are missing.",
            "missing_columns": missing,
        }

    classes = sorted(candidates_by_class)
    minimum_required = IDENTITY_SAMPLE_PER_CLASS * len(classes)
    if not classes or minimum_required > IDENTITY_SAMPLE_SIZE:
        return {
            "status": "NOT_POSSIBLE",
            "reason": "Observed class count exceeds the fixed sample capacity.",
            "observed_class_count": len(classes),
            "sample_size_target": IDENTITY_SAMPLE_SIZE,
        }

    insufficient = {
        name: len(candidates_by_class[name])
        for name in classes
        if len(candidates_by_class[name]) < IDENTITY_SAMPLE_PER_CLASS
    }
    if insufficient:
        return {
            "status": "NOT_POSSIBLE",
            "reason": "At least one class has fewer than six valid-coordinate candidates.",
            "insufficient_valid_rows_by_class": insufficient,
            "valid_coordinate_rows": valid_coordinate_rows,
            "invalid_coordinate_rows": invalid_coordinate_rows,
        }

    ordered = {
        name: sorted(
            candidates_by_class[name],
            key=lambda item: item["selection_hash"],
        )
        for name in classes
    }
    selected = {
        name: list(ordered[name][:IDENTITY_SAMPLE_PER_CLASS])
        for name in classes
    }
    remaining = IDENTITY_SAMPLE_SIZE - sum(len(rows) for rows in selected.values())
    allocation_order = sorted(
        classes,
        key=lambda name: (-len(ordered[name]), name),
    )
    while remaining:
        made_progress = False
        for name in allocation_order:
            next_index = len(selected[name])
            if next_index < len(ordered[name]):
                selected[name].append(ordered[name][next_index])
                remaining -= 1
                made_progress = True
                if remaining == 0:
                    break
        if not made_progress:
            return {
                "status": "NOT_POSSIBLE",
                "reason": "The valid-coordinate population cannot fill the fixed sample.",
                "valid_coordinate_rows": valid_coordinate_rows,
                "invalid_coordinate_rows": invalid_coordinate_rows,
            }

    objects = [
        item
        for name in classes
        for item in selected[name]
    ]
    objects.sort(key=lambda item: (item["classALeRCE"], item["selection_hash"]))
    canonical = json.dumps(
        objects, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    return {
        "status": "READY",
        "selection_seed": IDENTITY_SAMPLE_SEED,
        "selection_method": (
            "SHA-256 rank of seed|oid; six valid-coordinate objects per observed class, "
            "then deterministic round-robin extras ordered by descending class population "
            "and class name."
        ),
        "sample_size": len(objects),
        "sample_size_target": IDENTITY_SAMPLE_SIZE,
        "sample_role": "diagnostic positional-association pilot only; not a training cohort or Park minimum",
        "base_objects_per_class": IDENTITY_SAMPLE_PER_CLASS,
        "coordinate_unit": "degrees",
        "coordinate_frame": "NOT_DECLARED_IN_LABELLED_CSV",
        "coordinate_epoch": "NOT_DECLARED_IN_LABELLED_CSV",
        "valid_coordinate_rows": valid_coordinate_rows,
        "invalid_coordinate_rows": invalid_coordinate_rows,
        "invalid_coordinates_by_class": dict(sorted(invalid_coordinates_by_class.items())),
        "sample_class_counts": dict(sorted(Counter(item["classALeRCE"] for item in objects).items())),
        "sample_sha256": hashlib.sha256(canonical).hexdigest(),
        "objects": objects,
    }


def _digest(path: Path, algorithm: str) -> str:
    digest = hashlib.new(algorithm)
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _open_csv_member(archive: tarfile.TarFile, member: tarfile.TarInfo) -> BinaryIO:
    extracted = archive.extractfile(member)
    if extracted is None:
        raise ValueError(f"Cannot read archive member: {member.name}")
    return extracted


def classify_external_identifier(raw_value: object) -> dict[str, object]:
    """Describe identifier formatting without converting or normalizing the token.

    Values above 2**53 are flagged only as a potential binary64 integer
    precision risk. This does not prove that the publisher converted them
    through binary64 or that any precision was lost.
    """
    token = str(raw_value or "").strip()
    if not token:
        return {
            "format": "blank",
            "numeric_integer": False,
            "potential_binary64_precision_risk": False,
        }

    try:
        numeric = Decimal(token)
    except (InvalidOperation, ValueError):
        return {
            "format": "non_numeric",
            "numeric_integer": False,
            "potential_binary64_precision_risk": False,
        }

    if not numeric.is_finite():
        return {
            "format": "non_finite_numeric",
            "numeric_integer": False,
            "potential_binary64_precision_risk": False,
        }

    if "e" in token.lower():
        identifier_format = "scientific_notation"
    elif "." in token:
        identifier_format = "decimal_notation"
    else:
        identifier_format = "integer_notation"

    is_integer = numeric == numeric.to_integral_value()
    precision_risk = bool(is_integer and abs(numeric) > Decimal(2**53))
    return {
        "format": identifier_format,
        "numeric_integer": bool(is_integer),
        "potential_binary64_precision_risk": precision_risk,
    }


def audit_rows(rows: Iterable[dict[str, str]], fieldnames: list[str]) -> dict:
    label_column = next(
        (name for name in LABEL_COLUMN_CANDIDATES if name in fieldnames),
        None,
    )
    if OBJECT_ID_COLUMN not in fieldnames or label_column is None:
        raise ValueError(
            f"Required columns missing: {OBJECT_ID_COLUMN!r} and one of "
            f"{LABEL_COLUMN_CANDIDATES!r}; found {fieldnames}"
        )

    row_count = 0
    null_ids = 0
    null_labels = 0
    ids: set[str] = set()
    duplicate_ids: Counter[str] = Counter()
    labels_by_id: dict[str, set[str]] = {}
    class_counts: Counter[str] = Counter()
    source_counts: Counter[str] = Counter()
    id_source_counts: Counter[str] = Counter()
    id_source_format_rows: Counter[str] = Counter()
    id_source_format_tokens: dict[str, set[str]] = defaultdict(set)
    id_source_format_rows_by_source: dict[str, Counter[str]] = defaultdict(Counter)
    id_source_format_tokens_by_source: dict[str, dict[str, set[str]]] = defaultdict(
        lambda: defaultdict(set)
    )
    id_source_precision_risk_rows_by_source: Counter[str] = Counter()
    id_source_precision_risk_tokens_by_source: dict[str, set[str]] = defaultdict(set)
    class_id_source_format_rows: Counter[tuple[str, str]] = Counter()
    class_source_id_source_format_rows: Counter[tuple[str, str, str]] = Counter()
    source_id_pair_oids: dict[tuple[str, str], set[str]] = defaultdict(set)
    source_id_pair_classes: dict[tuple[str, str], set[str]] = defaultdict(set)
    oid_source_id_pairs: dict[str, set[tuple[str, str]]] = defaultdict(set)
    textual_source_id_pair_oids: dict[tuple[str, str], set[str]] = defaultdict(set)
    textual_source_id_pair_classes: dict[tuple[str, str], set[str]] = defaultdict(set)
    textual_oid_source_id_pairs: dict[str, set[tuple[str, str]]] = defaultdict(set)
    textual_rows_by_class: Counter[str] = Counter()
    blank_source_rows = 0
    blank_id_source_rows = 0
    column_nulls: Counter[str] = Counter()
    malformed_ids = 0
    identity_candidates: dict[str, list[dict]] = {}
    valid_coordinate_rows = 0
    invalid_coordinate_rows = 0
    invalid_coordinates_by_class: Counter[str] = Counter()
    sample_columns = {"ra", "dec", "source", "id_source"}
    missing_sample_columns = sorted(sample_columns.difference(fieldnames))

    for row in rows:
        row_count += 1
        for name in fieldnames:
            if row.get(name) is None or not str(row.get(name, "")).strip():
                column_nulls[name] += 1

        oid = str(row.get(OBJECT_ID_COLUMN, "") or "").strip()
        label = str(row.get(label_column, "") or "").strip()
        if not oid:
            null_ids += 1
        else:
            if not oid.isdigit():
                malformed_ids += 1
            if oid in ids:
                duplicate_ids[oid] += 1
            else:
                ids.add(oid)
            labels_by_id.setdefault(oid, set()).add(label)

        if not label:
            null_labels += 1
        else:
            class_counts[label] += 1

        source_value = str(row.get("source", "") or "").strip()
        id_source_value = str(row.get("id_source", "") or "").strip()
        if source_value:
            source_counts[source_value] += 1
        else:
            blank_source_rows += 1
        if id_source_value:
            id_source_counts[id_source_value] += 1
        else:
            blank_id_source_rows += 1

        identifier_info = classify_external_identifier(id_source_value)
        identifier_format = str(identifier_info["format"])
        source_namespace = source_value or "__BLANK_SOURCE__"
        id_source_format_rows[identifier_format] += 1
        id_source_format_tokens[identifier_format].add(id_source_value)
        id_source_format_rows_by_source[source_namespace][identifier_format] += 1
        id_source_format_tokens_by_source[source_namespace][identifier_format].add(
            id_source_value
        )
        if label:
            class_id_source_format_rows[(label, identifier_format)] += 1
            if source_value:
                class_source_id_source_format_rows[
                    (label, source_value, identifier_format)
                ] += 1

        if identifier_info["potential_binary64_precision_risk"]:
            id_source_precision_risk_rows_by_source[source_namespace] += 1
            id_source_precision_risk_tokens_by_source[source_namespace].add(
                id_source_value
            )

        if oid and source_value and id_source_value:
            source_id_pair = (source_value, id_source_value)
            source_id_pair_oids[source_id_pair].add(oid)
            oid_source_id_pairs[oid].add(source_id_pair)
            if label:
                source_id_pair_classes[source_id_pair].add(label)
            if identifier_format == "non_numeric":
                textual_source_id_pair_oids[source_id_pair].add(oid)
                textual_oid_source_id_pairs[oid].add(source_id_pair)
                textual_rows_by_class[label] += 1
                if label:
                    textual_source_id_pair_classes[source_id_pair].add(label)

        if oid and label and not missing_sample_columns:
            try:
                ra = float(row.get("ra", ""))
                dec = float(row.get("dec", ""))
            except (TypeError, ValueError):
                ra = float("nan")
                dec = float("nan")
            if math.isfinite(ra) and math.isfinite(dec) and 0.0 <= ra < 360.0 and -90.0 <= dec <= 90.0:
                valid_coordinate_rows += 1
                selection_hash = hashlib.sha256(
                    f"{IDENTITY_SAMPLE_SEED}|{oid}".encode("utf-8")
                ).hexdigest()
                identity_candidates.setdefault(label, []).append(
                    {
                        "oid": oid,
                        "classALeRCE": label,
                        "ra": ra,
                        "dec": dec,
                        "source": str(row.get("source", "") or "").strip(),
                        "id_source": str(row.get("id_source", "") or "").strip(),
                        "selection_hash": selection_hash,
                    }
                )
            else:
                invalid_coordinate_rows += 1
                invalid_coordinates_by_class[label] += 1

    observed_classes = set(class_counts)
    for class_name in observed_classes:
        identity_candidates.setdefault(class_name, [])
    identity_sample = _build_identity_sample(
        identity_candidates,
        valid_coordinate_rows=valid_coordinate_rows,
        invalid_coordinate_rows=invalid_coordinate_rows,
        invalid_coordinates_by_class=dict(invalid_coordinates_by_class),
        missing_columns=missing_sample_columns,
    )

    conflicting_ids = sorted(
        oid for oid, labels in labels_by_id.items()
        if oid and len({label for label in labels if label}) > 1
    )
    total_labels = sum(class_counts.values())
    if total_labels:
        probabilities = [count / total_labels for count in class_counts.values()]
        entropy = -sum(p * math.log(p) for p in probabilities)
        effective_classes = math.exp(entropy)
    else:
        entropy = 0.0
        effective_classes = 0.0

    multiple_oid_pairs = [
        {
            "source": source_name,
            "id_source": source_id,
            "oid_count": len(oids),
            "class_labels": sorted(source_id_pair_classes[(source_name, source_id)]),
        }
        for (source_name, source_id), oids in sorted(source_id_pair_oids.items())
        if len(oids) > 1
    ]
    conflicting_source_pairs = [
        {
            "source": source_name,
            "id_source": source_id,
            "class_labels": sorted(labels),
            "oid_count": len(source_id_pair_oids[(source_name, source_id)]),
        }
        for (source_name, source_id), labels in sorted(source_id_pair_classes.items())
        if len(labels) > 1
    ]
    oids_with_multiple_source_pairs = [
        {"oid": oid, "source_id_pair_count": len(pairs)}
        for oid, pairs in sorted(oid_source_id_pairs.items())
        if len(pairs) > 1
    ]
    source_group_counts_by_class: Counter[str] = Counter()
    for labels in source_id_pair_classes.values():
        if len(labels) == 1:
            source_group_counts_by_class[next(iter(labels))] += 1
    groups_by_class = {
        class_name: int(source_group_counts_by_class.get(class_name, 0))
        for class_name in sorted(observed_classes)
    }
    group_size_distribution = Counter(
        len(oids) for oids in source_id_pair_oids.values()
    )
    minimum_groups_per_class = (
        min(groups_by_class.values()) if groups_by_class else 0
    )
    source_grouping_diagnostics = {
        "group_key": ["source", "id_source"],
        "unique_groups": len(source_id_pair_oids),
        "groups_by_class": groups_by_class,
        "group_size_distribution_oids_per_group": {
            str(size): count for size, count in sorted(group_size_distribution.items())
        },
        "groups_with_multiple_oids": len(multiple_oid_pairs),
        "groups_with_conflicting_labels": len(conflicting_source_pairs),
        "oids_with_multiple_groups": len(oids_with_multiple_source_pairs),
        "minimum_groups_per_class": minimum_groups_per_class,
        "max_folds_by_group_count_only": minimum_groups_per_class,
        "interpretation": (
            "The (source, id_source) pair is a raw lexical catalogue crosswalk "
            "candidate only. It is not proof of physical-source identity and is "
            "not approved as a split key until source-native identifier fidelity "
            "is verified. Numeric identifier tokens above 2**53 have a potential "
            "binary64 precision risk; this audit does not prove precision loss. "
            "The fold ceiling is a necessary group-count bound, not a guarantee "
            "that stratified group folds will contain every class."
        ),
    }
    textual_multiple_oid_pairs = [
        (pair, oids)
        for pair, oids in textual_source_id_pair_oids.items()
        if len(oids) > 1
    ]
    textual_conflicting_pairs = [
        (pair, labels)
        for pair, labels in textual_source_id_pair_classes.items()
        if len(labels) > 1
    ]
    textual_oids_with_multiple_pairs = [
        oid for oid, pairs in textual_oid_source_id_pairs.items() if len(pairs) > 1
    ]
    textual_groups_by_class: Counter[str] = Counter()
    for labels in textual_source_id_pair_classes.values():
        if len(labels) == 1:
            textual_groups_by_class[next(iter(labels))] += 1
    textual_classes = set(textual_rows_by_class)
    textual_minimum_groups = (
        min(textual_groups_by_class.get(name, 0) for name in textual_classes)
        if textual_classes
        else 0
    )
    textual_identifier_candidate = {
        "selection_rule": (
            "Diagnostic subset only: retain rows whose published id_source token "
            "is non-numeric text; preserve the exact token and source namespace. "
            "Exclude integer, decimal and scientific-notation tokens."
        ),
        "row_count": sum(textual_rows_by_class.values()),
        "unique_oids": len(textual_oid_source_id_pairs),
        "unique_source_id_pairs": len(textual_source_id_pair_oids),
        "rows_by_class": dict(sorted(textual_rows_by_class.items())),
        "groups_by_class": {
            name: int(textual_groups_by_class.get(name, 0))
            for name in sorted(textual_classes)
        },
        "observed_class_count": len(textual_classes),
        "groups_with_multiple_oids": len(textual_multiple_oid_pairs),
        "groups_with_conflicting_labels": len(textual_conflicting_pairs),
        "oids_with_multiple_source_id_pairs": len(textual_oids_with_multiple_pairs),
        "minimum_groups_per_class": textual_minimum_groups,
        "max_folds_by_group_count_only": textual_minimum_groups,
        "source_native_fidelity_verified": False,
        "physical_identity_verified": False,
        "split_key_approval": "NOT_APPROVED",
        "cohort_approval": "NOT_APPROVED",
        "interpretation": (
            "This is a conservative lexical-format sensitivity analysis, not an "
            "accepted cohort. Non-numeric formatting does not prove source-native "
            "identifier fidelity or physical identity. Group counts are only a "
            "necessary bound for later leakage-aware split design."
        ),
    }
    source_id_pair_crosswalk = {
        "namespace_field": "source",
        "identifier_field": "id_source",
        "unique_nonempty_source_id_pairs": len(source_id_pair_oids),
        "source_id_pairs_with_multiple_alerce_oids": len(multiple_oid_pairs),
        "source_id_pairs_with_multiple_classes": len(conflicting_source_pairs),
        "alerce_oids_with_multiple_source_id_pairs": len(
            oids_with_multiple_source_pairs
        ),
        "multiple_oid_pair_examples": multiple_oid_pairs[:25],
        "conflicting_class_pair_examples": conflicting_source_pairs[:25],
        "multi_source_oid_examples": oids_with_multiple_source_pairs[:25],
        "split_key_approval": "NOT_APPROVED_PENDING_SOURCE_NATIVE_ID_FIDELITY",
        "interpretation": (
            "External-catalog namespace/id pair diagnostics only; this is not proof "
            "of physical-source identity. Preserve the published lexical token. "
            "Do not use numeric-form pairs as approved split keys until source-native "
            "identifier fidelity is verified."
        ),
    }

    return {
        "row_count": row_count,
        "unique_nonempty_object_ids": len(ids),
        "null_object_id_rows": null_ids,
        "non_numeric_object_id_rows": malformed_ids,
        "duplicate_object_id_groups": len(duplicate_ids),
        "duplicate_object_id_excess_rows": sum(duplicate_ids.values()),
        "conflicting_label_object_ids": len(conflicting_ids),
        "conflicting_label_object_id_examples": conflicting_ids[:25],
        "null_label_rows": null_labels,
        "class_counts": dict(sorted(class_counts.items())),
        "source_counts": dict(sorted(source_counts.items())),
        "id_source_counts": dict(sorted(id_source_counts.items())),
        "source_id_pair_crosswalk": source_id_pair_crosswalk,
        "source_grouping_diagnostics": source_grouping_diagnostics,
        "identifier_format_by_class": {
            class_name: dict(sorted({
                format_name: count
                for (name, format_name), count in class_id_source_format_rows.items()
                if name == class_name
            }.items()))
            for class_name in sorted(class_counts)
        },
        "identifier_format_by_class_and_source": {
            f"{class_name}|{source_name}": {
                format_name: count
                for (name, source, format_name), count
                in class_source_id_source_format_rows.items()
                if name == class_name and source == source_name
            }
            for class_name, source_name in sorted(
                {(name, source) for name, source, _ in class_source_id_source_format_rows}
            )
        },
        "textual_identifier_candidate": textual_identifier_candidate,
        "numeric_id_format_audit": {
            "schema_version": "external-id-format-audit-v1",
            "status": "UNVERIFIED",
            "row_counts_by_format": dict(sorted(id_source_format_rows.items())),
            "unique_tokens_by_format": {
                key: len(value)
                for key, value in sorted(id_source_format_tokens.items())
            },
            "rows_by_source": {
                source: dict(sorted(counts.items()))
                for source, counts in sorted(id_source_format_rows_by_source.items())
            },
            "unique_tokens_by_source": {
                source: {
                    key: len(tokens)
                    for key, tokens in sorted(formats.items())
                }
                for source, formats in sorted(id_source_format_tokens_by_source.items())
            },
            "potential_binary64_precision_risk_rows_by_source": dict(
                sorted(id_source_precision_risk_rows_by_source.items())
            ),
            "potential_binary64_precision_risk_unique_tokens_by_source": {
                source: len(tokens)
                for source, tokens in sorted(
                    id_source_precision_risk_tokens_by_source.items()
                )
            },
            "precision_loss_confirmed": False,
            "source_native_fidelity_verified": False,
            "interpretation": (
                "This is a lexical-format risk diagnostic. Large integer-valued "
                "numeric tokens can lose identifier precision if converted through "
                "IEEE-754 binary64. The report does not prove that such conversion "
                "occurred or that precision was lost. Published tokens are preserved "
                "as strings. Source-native identifier fidelity remains unverified."
            ),
        },
        "blank_source_rows": blank_source_rows,
        "blank_id_source_rows": blank_id_source_rows,
        "observed_class_count": len(observed_classes),
        "class_entropy_nats": round(entropy, 6),
        "effective_number_of_classes": round(effective_classes, 6),
        "column_null_counts": dict(sorted(column_nulls.items())),
        "label_column": label_column,
        "columns": fieldnames,
        "identity_sample": identity_sample,
        "_object_ids": ids,
    }


def _id_set_digest(values: set[str]) -> str:
    payload = "\n".join(sorted(values)).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def audit_csv_member(archive: tarfile.TarFile, member: tarfile.TarInfo) -> tuple[dict, set[str]]:
    """Stream-audit a CSV member and retain only its source identifier set."""
    with _open_csv_member(archive, member) as raw:
        text = io.TextIOWrapper(raw, encoding="utf-8-sig", newline="")
        reader = csv.DictReader(text)
        if reader.fieldnames is None:
            raise ValueError(f"CSV member has no header: {member.name}")
        fieldnames = list(reader.fieldnames)
        id_column = OBJECT_ID_COLUMN if OBJECT_ID_COLUMN in fieldnames else None
        ids: set[str] = set()
        duplicate_ids: Counter[str] = Counter()
        column_nulls: Counter[str] = Counter()
        row_count = 0
        null_id_rows = 0
        for row in reader:
            row_count += 1
            for name in fieldnames:
                if row.get(name) is None or not str(row.get(name, "")).strip():
                    column_nulls[name] += 1
            if id_column is not None:
                value = str(row.get(id_column, "") or "").strip()
                if not value:
                    null_id_rows += 1
                elif value in ids:
                    duplicate_ids[value] += 1
                else:
                    ids.add(value)

    summary = {
        "row_count": row_count,
        "columns": fieldnames,
        "column_count": len(fieldnames),
        "object_id_column": id_column,
        "unique_nonempty_object_ids": len(ids),
        "null_object_id_rows": null_id_rows if id_column else None,
        "duplicate_object_id_groups": len(duplicate_ids) if id_column else None,
        "duplicate_object_id_excess_rows": sum(duplicate_ids.values()) if id_column else None,
        "object_id_set_sha256": _id_set_digest(ids) if id_column else None,
        "column_null_counts": dict(sorted(column_nulls.items())),
    }
    return summary, ids


def _id_crosswalk(left_name: str, right_name: str, left: set[str], right: set[str]) -> dict:
    if not left or not right:
        return {
            "status": "NOT_POSSIBLE",
            "left_member": left_name,
            "right_member": right_name,
            "reason": "A source-native oid column or non-empty identifier set is unavailable.",
        }
    intersection = left & right
    return {
        "status": "MEASURED",
        "left_member": left_name,
        "right_member": right_name,
        "left_unique_ids": len(left),
        "right_unique_ids": len(right),
        "intersection_ids": len(intersection),
        "left_ids_missing_from_right": len(left - right),
        "right_ids_not_in_left": len(right - left),
        "left_coverage_in_right": round(len(intersection) / len(left), 8),
        "intersection_id_set_sha256": _id_set_digest(intersection),
    }


def reconstruct_model_input_features(
    fieldnames: list[str],
    training_code: dict,
    baseline_feature_columns: list[str] | None = None,
) -> dict:
    """Reconstruct the published ALeRCE model input list from its pinned notebook rules."""
    excluded = list(training_code.get("excluded_columns", []))
    additional_dropped = list(training_code.get("additional_dropped_columns", []))
    required = {OBJECT_ID_COLUMN, *excluded, *additional_dropped}
    missing = sorted(required.difference(fieldnames))
    duplicate_columns = sorted(
        name for name, count in Counter(fieldnames).items() if count > 1
    )
    if missing or duplicate_columns:
        return {
            "status": "NOT_POSSIBLE",
            "reason": "Feature CSV columns do not satisfy the pinned training-code contract.",
            "missing_columns": missing,
            "duplicate_columns": duplicate_columns,
            "source_notebook": {
                "repository": training_code.get("repository"),
                "repository_commit_sha": training_code.get("repository_commit_sha"),
                "notebook_path": training_code.get("notebook_path"),
                "notebook_git_blob_sha": training_code.get("notebook_git_blob_sha"),
            },
            "training_approval": "NOT_GRANTED",
        }

    excluded_set = set(excluded)
    additional_dropped_set = set(additional_dropped)
    model_features = [
        name
        for name in fieldnames
        if name != OBJECT_ID_COLUMN
        and name not in excluded_set
        and name not in additional_dropped_set
    ]
    feature_payload = json.dumps(
        model_features, ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8")
    baseline = list(baseline_feature_columns or [])
    overlap = sorted(set(model_features).intersection(baseline))
    expected_count = int(training_code.get("paper_feature_count", 0))
    feature_count = len(model_features)
    feature_grouping = training_code.get("feature_grouping", {})
    inferred_external_features = list(
        feature_grouping.get("inferred_external_or_metadata_feature_names", [])
    )
    return {
        "status": (
            "RECONSTRUCTED_SOURCE_LEVEL"
            if feature_count == expected_count
            else "FEATURE_COUNT_MISMATCH"
        ),
        "source_csv_column_count": len(fieldnames),
        "source_non_oid_column_count": sum(name != OBJECT_ID_COLUMN for name in fieldnames),
        "excluded_columns": excluded,
        "excluded_column_count": len(excluded),
        "additional_dropped_columns": additional_dropped,
        "model_input_feature_count": feature_count,
        "paper_reported_feature_count": expected_count,
        "feature_count_matches_paper": feature_count == expected_count,
        "model_input_feature_columns": model_features,
        "model_input_feature_order": "source CSV column order after exclusions",
        "model_input_feature_list_sha256": hashlib.sha256(feature_payload).hexdigest(),
        "baseline_feature_schema": training_code.get("baseline_feature_manifest"),
        "baseline_feature_count": len(baseline),
        "exact_name_overlap_with_v0_2": overlap,
        "exact_name_overlap_count": len(overlap),
        "feature_grouping": {
            "published_ztf_feature_count": feature_grouping.get(
                "published_ztf_feature_count"
            ),
            "inferred_external_or_metadata_feature_names": inferred_external_features,
            "inferred_external_or_metadata_feature_count": len(
                inferred_external_features
            ),
            "inferred_external_features_present": all(
                name in model_features for name in inferred_external_features
            ),
            "basis": feature_grouping.get("basis"),
            "validation_status": feature_grouping.get(
                "validation_status", "NOT_PROVIDED"
            ),
        },
        "exact_name_comparison_note": (
            "Exact string comparison only; zero overlap does not prove scientific "
            "non-equivalence or establish a valid feature mapping."
        ),
        "training_algorithm": training_code.get("algorithm"),
        "estimators_per_hierarchical_component": training_code.get(
            "estimators_per_hierarchical_component"
        ),
        "hierarchical_model_components": training_code.get(
            "hierarchical_model_components", []
        ),
        "notebook_reporting_label_order": training_code.get(
            "notebook_reporting_label_order", []
        ),
        "model_probability_order_source": training_code.get(
            "model_probability_order_source"
        ),
        "split_policy": training_code.get("split_policy", {}),
        "source_notebook": {
            "repository": training_code.get("repository"),
            "repository_commit_sha": training_code.get("repository_commit_sha"),
            "notebook_path": training_code.get("notebook_path"),
            "notebook_git_blob_sha": training_code.get("notebook_git_blob_sha"),
            "license": training_code.get("license"),
            "paper_reference": training_code.get("paper_reference"),
        },
        "notebook_execution_reproduced": bool(
            training_code.get("notebook_execution_reproduced", False)
        ),
        "training_approval": training_code.get("training_approval", "NOT_GRANTED"),
    }


def _load_default_benchmark_config() -> dict:
    config_path = (
        Path(__file__).resolve().parents[1]
        / "configs/benchmarks/alerce_reference_frozen_20200609.json"
    )
    return json.loads(config_path.read_text(encoding="utf-8"))


def _load_baseline_feature_columns(training_code: dict) -> list[str]:
    relative_path = training_code.get("baseline_feature_manifest")
    if not relative_path:
        return []
    manifest_path = Path(__file__).resolve().parents[1] / relative_path
    if not manifest_path.is_file():
        return []
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    columns = manifest.get("feature_columns", [])
    return list(columns) if isinstance(columns, list) else []


def _population_overlap_interpretation(
    crosswalks: dict,
    other_member_audits: dict,
) -> dict:
    features = crosswalks["labelled_to_features"]
    outputs = crosswalks["labelled_to_unlabeled_outputs"]
    full_coverage = (
        features.get("status") == "MEASURED"
        and outputs.get("status") == "MEASURED"
        and features.get("left_coverage_in_right") == 1.0
        and outputs.get("left_coverage_in_right") == 1.0
    )
    return {
        "status": (
            "FULL_LABELLED_ID_COVERAGE_IN_BOTH_COMPANION_TABLES"
            if full_coverage
            else "PARTIAL_OR_UNAVAILABLE_CROSSWALK"
        ),
        "labelled_unique_oids": features.get("left_unique_ids"),
        "feature_table_rows": other_member_audits.get(
            "features_for_lc_classifier_20200609.csv", {}
        ).get("row_count"),
        "classifier_output_rows": other_member_audits.get(
            "ALeRCE_lc_classifier_outputs_ZTF_unlabeled_set_20200609.csv", {}
        ).get("row_count"),
        "labelled_coverage_in_feature_table": features.get("left_coverage_in_right"),
        "labelled_coverage_in_classifier_output": outputs.get("left_coverage_in_right"),
        "interpretation": (
            "All labelled-set OIDs occur in both companion tables. This is consistent "
            "with the paper's larger ZTF classification population and must not be "
            "interpreted as a contradiction or as proof of independent labels."
            if full_coverage
            else "The available crosswalk does not establish full labelled-set coverage."
        ),
    }


def audit_archive(
    archive_path: Path,
    benchmark_config: dict | None = None,
    baseline_feature_columns: list[str] | None = None,
) -> dict:
    if not archive_path.is_file():
        raise FileNotFoundError(archive_path)

    config = benchmark_config or _load_default_benchmark_config()
    training_code = config.get("training_code", {})
    baseline_columns = (
        list(baseline_feature_columns)
        if baseline_feature_columns is not None
        else _load_baseline_feature_columns(training_code)
    )
    actual_md5 = _digest(archive_path, "md5")
    actual_sha256 = _digest(archive_path, "sha256")
    with tarfile.open(archive_path, mode="r:gz") as archive:
        members = [m for m in archive.getmembers() if m.isfile()]
        basenames = [Path(m.name).name for m in members]
        required = [name for name in basenames if name in EXPECTED_MEMBERS]
        if set(required) != EXPECTED_MEMBERS or len(required) != len(EXPECTED_MEMBERS):
            raise ValueError(
                "Archive member contract mismatch: "
                f"expected={sorted(EXPECTED_MEMBERS)}, observed={sorted(basenames)}"
            )
        labelled_members = [
            member for member in members
            if Path(member.name).name == "labeled_set_lc_classifier_SanchezSaez_2020.csv"
        ]
        if len(labelled_members) != 1:
            raise ValueError(f"Expected one labelled-set CSV, found {len(labelled_members)}")

        with _open_csv_member(archive, labelled_members[0]) as raw:
            text = io.TextIOWrapper(raw, encoding="utf-8-sig", newline="")
            reader = csv.DictReader(text)
            if reader.fieldnames is None:
                raise ValueError("Labelled-set CSV has no header")
            row_audit = audit_rows(reader, list(reader.fieldnames))
        labelled_ids = row_audit.pop("_object_ids")

        other_member_audits: dict[str, dict] = {}
        other_member_ids: dict[str, set[str]] = {}
        for member in members:
            basename = Path(member.name).name
            if basename == "labeled_set_lc_classifier_SanchezSaez_2020.csv":
                continue
            if basename in EXPECTED_MEMBERS:
                summary, identifiers = audit_csv_member(archive, member)
                other_member_audits[basename] = summary
                other_member_ids[basename] = identifiers

        features_name = "features_for_lc_classifier_20200609.csv"
        unlabeled_name = "ALeRCE_lc_classifier_outputs_ZTF_unlabeled_set_20200609.csv"
        crosswalks = {
            "labelled_to_features": _id_crosswalk(
                "labeled_set_lc_classifier_SanchezSaez_2020.csv",
                features_name,
                labelled_ids,
                other_member_ids.get(features_name, set()),
            ),
            "labelled_to_unlabeled_outputs": _id_crosswalk(
                "labeled_set_lc_classifier_SanchezSaez_2020.csv",
                unlabeled_name,
                labelled_ids,
                other_member_ids.get(unlabeled_name, set()),
            ),
        }

    feature_schema = reconstruct_model_input_features(
        other_member_audits.get(features_name, {}).get("columns", []),
        training_code,
        baseline_columns,
    )
    population_overlap = _population_overlap_interpretation(
        crosswalks,
        other_member_audits,
    )

    return {
        "schema_version": "1.1",
        "benchmark_id": "alerce_reference_frozen_20200609",
        "source": "Zenodo 4279623",
        "doi": "10.5281/zenodo.4279623",
        "published_version": "v1",
        "published_at": "2020-11-18",
        "data_cutoff": "2020-06-09",
        "license": "CC BY 4.0",
        "license_url": "https://creativecommons.org/licenses/by/4.0/",
        "license_evidence": {
            "source": "Zenodo record rights metadata",
            "record_url": "https://zenodo.org/records/4279623",
            "record_version": "v1",
            "verified_at": "2026-12-02",
        },
        "object_id_format_note": (
            "Object IDs are source-native strings; non-numeric values are not invalid."
        ),
        "archive": {
            "filename": archive_path.name,
            "size_bytes": archive_path.stat().st_size,
            "expected_md5": ARCHIVE_MD5,
            "actual_md5": actual_md5,
            "md5_match": actual_md5 == ARCHIVE_MD5,
            "sha256": actual_sha256,
        },
        "archive_member_count": len(members),
        "archive_members": sorted(basenames),
        "labelled_set": row_audit,
        "other_archive_csvs": other_member_audits,
        "identifier_crosswalks": crosswalks,
        "population_overlap_interpretation": population_overlap,
        "published_model_feature_schema": feature_schema,
        "scientific_interpretation": {
            "label_status": "weak_reference_labels_not_independent_ground_truth",
            "training_approval": "NOT_GRANTED",
            "notes": [
                "ALeRCE labels are catalogue-derived and inherit source-catalogue limitations.",
                "This audit checks archive-member schemas, row/identifier integrity and labelled-set structure, not astrophysical truth.",
                "The labelled-set OIDs are fully represented in both companion tables; the published paper describes the broader 868,371-source ZTF classification population.",
                "This population overlap is not a contradiction and does not turn classifier outputs into ground-truth labels.",
                "The crosswalk is exact ZTF OID equality in the archive tables; it is not an independent astrometric confirmation of astrophysical identity.",
                "The 152-feature list is reconstructed from a pinned public training notebook and archive column header; the notebook was not executed in this audit.",
                "The paper reports 142 ZTF-derived features plus 10 other features; names for the 10 external/metadata inputs are source-name inferences and are not independently validated here.",
                "The pinned notebook trains a hierarchical BalancedRandomForest, not XGBoost or LightGBM.",
                "The notebook's stratified 80/20 train-test split does not set random_state, so the exact historical split is not reproducible from this notebook alone.",
                "Exact-name feature overlap with v0.2 is a schema comparison only; no automatic feature mapping is implied.",
                "Object-ID uniqueness does not establish independence from other benchmark sources.",
                "The frozen 2020-06-09 snapshot is not a live DR24 dataset.",
            ],
        },
        "disposition": (
            "FAIL_ARCHIVE_HASH" if actual_md5 != ARCHIVE_MD5
            else "AUDIT_REVIEW_REQUIRED"
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = audit_archive(args.archive)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "disposition": report["disposition"],
        "archive_md5_match": report["archive"]["md5_match"],
        "labelled_rows": report["labelled_set"]["row_count"],
        "unique_oids": report["labelled_set"]["unique_nonempty_object_ids"],
        "observed_classes": report["labelled_set"]["observed_class_count"],
        "other_csv_rows": {
            name: audit["row_count"] for name, audit in report["other_archive_csvs"].items()
        },
        "published_model_feature_count": report["published_model_feature_schema"].get(
            "model_input_feature_count"
        ),
        "exact_name_overlap_with_v0_2": report["published_model_feature_schema"].get(
            "exact_name_overlap_count"
        ),
        "output": str(args.output),
    }, indent=2))
    return 0 if report["archive"]["md5_match"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
