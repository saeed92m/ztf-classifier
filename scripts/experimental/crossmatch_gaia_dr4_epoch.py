"""Epoch-aware Gaia DR4 astrometric cross-match for a pinned 41-source sample.

All Gaia matches remain positional candidates. This tool does not assert
physical identity or transfer catalogue labels.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import os
import time
from datetime import UTC, datetime
from pathlib import Path
import zipfile
from typing import Any

import numpy as np
import pandas as pd
import requests
from astropy.coordinates import SkyCoord
from astropy.time import Time
import astropy.units as u

GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
GAIA_RELEASE = "Gaia DR4"
GAIA_LICENSE = "CC BY-NC 3.0 IGO"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def angular_separation_arcsec(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    a = SkyCoord(ra=ra1 * u.deg, dec=dec1 * u.deg, frame="icrs")
    b = SkyCoord(ra=ra2 * u.deg, dec=dec2 * u.deg, frame="icrs")
    return float(a.separation(b).arcsec)


def propagate_to_epoch(
    row: dict[str, Any],
    target_epoch: float = 2000.0,
    target_epoch_scale: str = "tt",
) -> tuple[float, float, bool]:
    ra = float(row["ra"])
    dec = float(row["dec"])
    values = [row.get("pmra"), row.get("pmdec"), row.get("ref_epoch")]
    if any(pd.isna(value) for value in values):
        return ra, dec, False
    try:
        coordinate = SkyCoord(
            ra=ra * u.deg,
            dec=dec * u.deg,
            pm_ra_cosdec=float(row["pmra"]) * u.mas / u.yr,
            pm_dec=float(row["pmdec"]) * u.mas / u.yr,
            obstime=Time(float(row["ref_epoch"]), format="jyear", scale="tcb"),
            frame="icrs",
        )
        propagated = coordinate.apply_space_motion(
            new_obstime=Time(
                target_epoch, format="jyear", scale=target_epoch_scale
            )
        )
        return float(propagated.ra.deg), float(propagated.dec.deg), True
    except (TypeError, ValueError, OverflowError):
        return ra, dec, False


def build_adql(sources: list[dict[str, Any]], radius_arcsec: float) -> str:
    radius_deg = radius_arcsec / 3600.0
    clauses = [
        "CONTAINS(POINT('ICRS', g.ra, g.dec), "
        f"CIRCLE('ICRS', {source['ra_j2000_deg']:.12f}, "
        f"{source['dec_j2000_deg']:.12f}, {radius_deg:.12f})) = 1"
        for source in sources
    ]
    return (
        "SELECT TOP 50000 g.source_id, g.ra, g.dec, g.ra_error, g.dec_error, "
        "g.ra_dec_corr, g.pmra, g.pmra_error, g.pmdec, g.pmdec_error, "
        "g.ra_pmra_corr, g.ra_pmdec_corr, g.dec_pmra_corr, g.dec_pmdec_corr, "
        "g.pmra_pmdec_corr, g.parallax, g.parallax_error, g.ref_epoch, g.ruwe "
        "FROM gaiadr4.gaia_source AS g WHERE "
        + " OR ".join(f"({clause})" for clause in clauses)
    )


def query_gaia(
    adql: str,
    timeout: int = 300,
    max_attempts: int = 5,
) -> tuple[pd.DataFrame, int, list[int]]:
    statuses: list[int] = []
    response = None
    for attempt in range(1, max_attempts + 1):
        try:
            response = requests.post(
                GAIA_TAP,
                data={
                    "REQUEST": "doQuery",
                    "LANG": "ADQL",
                    "FORMAT": "csv",
                    "QUERY": adql,
                },
                headers={"User-Agent": "ztf-classifier-phase-alpha/1.0"},
                timeout=timeout,
            )
            statuses.append(response.status_code)
            if response.status_code in {429, 500, 502, 503, 504}:
                if attempt == max_attempts:
                    response.raise_for_status()
                retry_after = response.headers.get("Retry-After")
                delay = (
                    min(120, max(1, int(retry_after)))
                    if retry_after and retry_after.isdigit()
                    else min(60, 5 * (2 ** (attempt - 1)))
                )
                time.sleep(delay)
                continue
            response.raise_for_status()
            break
        except requests.RequestException:
            if attempt == max_attempts:
                raise
            time.sleep(min(60, 5 * (2 ** (attempt - 1))))
    if response is None:
        raise RuntimeError("Gaia TAP request did not return a response.")
    content = response.text
    if not content.strip() or content.lstrip().startswith("<?xml"):
        raise RuntimeError(f"Gaia TAP returned a non-CSV response: {content[:1000]}")
    from io import StringIO

    return pd.read_csv(StringIO(content)), len(statuses), statuses

def astrometric_covariance_to_epoch(
    row: dict[str, Any],
    target_epoch: float = 2000.0,
    target_epoch_scale: str = "tt",
) -> dict[str, Any]:
    """Propagate Gaia's full 4-parameter astrometric covariance to one epoch.

    The 4x4 covariance block covers alpha-star, declination, and both proper
    motion components. Parallax, radial velocity and perspective acceleration
    are not included. Missing or invalid covariance is reported, not guessed.
    """
    required = (
        "ra_error",
        "dec_error",
        "ra_dec_corr",
        "pmra",
        "pmra_error",
        "pmdec",
        "pmdec_error",
        "ra_pmra_corr",
        "ra_pmdec_corr",
        "dec_pmra_corr",
        "dec_pmdec_corr",
        "pmra_pmdec_corr",
        "ref_epoch",
    )
    if any(pd.isna(row.get(name)) for name in required):
        return {"status": "INCOMPLETE"}
    values = {name: float(row[name]) for name in required}
    error_names = ("ra_error", "dec_error", "pmra_error", "pmdec_error")
    motion_names = ("pmra", "pmdec", "ref_epoch")
    if any(not math.isfinite(values[name]) for name in motion_names):
        return {"status": "INVALID"}
    if any(not math.isfinite(values[name]) or values[name] < 0 for name in error_names):
        return {"status": "INVALID"}
    correlation_names = (
        "ra_dec_corr",
        "ra_pmra_corr",
        "ra_pmdec_corr",
        "dec_pmra_corr",
        "dec_pmdec_corr",
        "pmra_pmdec_corr",
    )
    if any(
        not math.isfinite(values[name]) or not -1.0 <= values[name] <= 1.0
        for name in correlation_names
    ):
        return {"status": "INVALID"}

    ra_error = values["ra_error"]
    dec_error = values["dec_error"]
    pmra_error = values["pmra_error"]
    pmdec_error = values["pmdec_error"]
    position = np.array(
        [
            [
                ra_error**2,
                ra_error * dec_error * values["ra_dec_corr"],
            ],
            [
                ra_error * dec_error * values["ra_dec_corr"],
                dec_error**2,
            ],
        ],
        dtype=float,
    )
    motion = np.array(
        [
            [
                pmra_error**2,
                pmra_error * pmdec_error * values["pmra_pmdec_corr"],
            ],
            [
                pmra_error * pmdec_error * values["pmra_pmdec_corr"],
                pmdec_error**2,
            ],
        ],
        dtype=float,
    )
    cross = np.array(
        [
            [
                ra_error * pmra_error * values["ra_pmra_corr"],
                ra_error * pmdec_error * values["ra_pmdec_corr"],
            ],
            [
                dec_error * pmra_error * values["dec_pmra_corr"],
                dec_error * pmdec_error * values["dec_pmdec_corr"],
            ],
        ],
        dtype=float,
    )
    joint = np.block([[position, cross], [cross.T, motion]])
    eigenvalues = np.linalg.eigvalsh(joint)
    tolerance = max(1.0, float(np.max(np.abs(eigenvalues)))) * 1e-10
    if float(np.min(eigenvalues)) < -tolerance:
        return {"status": "INVALID"}

    reference_time = Time(values["ref_epoch"], format="jyear", scale="tcb")
    target_time = Time(target_epoch, format="jyear", scale=target_epoch_scale)
    delta_years = float((target_time - reference_time).to_value(u.yr))
    propagated = position + delta_years * (cross + cross.T) + delta_years**2 * motion
    propagated_eigenvalues = np.linalg.eigvalsh(propagated)
    propagated_tolerance = max(
        1.0, float(np.max(np.abs(propagated_eigenvalues)))
    ) * 1e-10
    if float(np.min(propagated_eigenvalues)) < -propagated_tolerance:
        return {"status": "INVALID"}

    return {
        "status": "COMPLETE",
        "position_covariance": position,
        "proper_motion_covariance": motion,
        "position_pm_cross_covariance": cross,
        "propagated_position_covariance": propagated,
    }


def match_sources(
    sources: list[dict[str, Any]],
    gaia: pd.DataFrame,
    radius_arcsec: float,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    required = {
        "source_id", "ra", "dec", "ra_error", "dec_error", "ra_dec_corr",
        "parallax", "parallax_error", "pmra", "pmra_error", "pmdec",
        "pmdec_error", "ra_pmra_corr", "ra_pmdec_corr", "dec_pmra_corr",
        "dec_pmdec_corr", "pmra_pmdec_corr", "ref_epoch", "ruwe",
    }
    missing = sorted(required - set(gaia.columns))
    if missing:
        raise ValueError("Gaia DR4 response missing columns: " + ", ".join(missing))

    candidates = []
    summaries = []
    for source in sources:
        local = []
        for row in gaia.to_dict(orient="records"):
            ra = float(row["ra"])
            dec = float(row["dec"])
            raw_sep = angular_separation_arcsec(
                source["ra_j2000_deg"], source["dec_j2000_deg"], ra, dec
            )
            propagated_ra, propagated_dec, pm_applied = propagate_to_epoch(row, 2000.0)
            propagated_sep = angular_separation_arcsec(
                source["ra_j2000_deg"], source["dec_j2000_deg"],
                propagated_ra, propagated_dec,
            )
            if min(raw_sep, propagated_sep) > radius_arcsec:
                continue
            covariance = astrometric_covariance_to_epoch(
                row, target_epoch=2000.0, target_epoch_scale="tt"
            )
            position_covariance = covariance.get("position_covariance")
            motion_covariance = covariance.get("proper_motion_covariance")
            cross_covariance = covariance.get("position_pm_cross_covariance")
            propagated_covariance = covariance.get("propagated_position_covariance")
            sigma_ra = (
                None
                if propagated_covariance is None
                else float(math.sqrt(max(0.0, propagated_covariance[0, 0])))
            )
            sigma_dec = (
                None
                if propagated_covariance is None
                else float(math.sqrt(max(0.0, propagated_covariance[1, 1])))
            )
            item = {
                "source_id": source["source_id"],
                "source_class": source["source_class"],
                "source_ra_j2000_deg": source["ra_j2000_deg"],
                "source_dec_j2000_deg": source["dec_j2000_deg"],
                "source_coordinate_origin": "ASASSN-V designation coordinate tokens",
                "source_coordinate_uncertainty_status": "NOT_PROVIDED",
                "gaia_source_id": int(row["source_id"]),
                "gaia_ra_at_ref_epoch_deg": ra,
                "gaia_dec_at_ref_epoch_deg": dec,
                "gaia_ra_j2000_deg": propagated_ra,
                "gaia_dec_j2000_deg": propagated_dec,
                "gaia_ref_epoch_jyear": None if pd.isna(row["ref_epoch"]) else float(row["ref_epoch"]),
                "gaia_ref_epoch_scale": "TCB",
                "gaia_pmra_mas_per_year": None if pd.isna(row["pmra"]) else float(row["pmra"]),
                "gaia_pmdec_mas_per_year": None if pd.isna(row["pmdec"]) else float(row["pmdec"]),
                "gaia_pmra_error_mas_per_year": None if pd.isna(row["pmra_error"]) else float(row["pmra_error"]),
                "gaia_pmdec_error_mas_per_year": None if pd.isna(row["pmdec_error"]) else float(row["pmdec_error"]),
                "gaia_ra_error_mas": None if pd.isna(row["ra_error"]) else float(row["ra_error"]),
                "gaia_dec_error_mas": None if pd.isna(row["dec_error"]) else float(row["dec_error"]),
                "gaia_parallax_mas": None if pd.isna(row["parallax"]) else float(row["parallax"]),
                "gaia_parallax_error_mas": None if pd.isna(row["parallax_error"]) else float(row["parallax_error"]),
                "gaia_ruwe": None if pd.isna(row["ruwe"]) else float(row["ruwe"]),
                "gaia_covariance_status": covariance["status"],
                "gaia_pos_cov_east_east_mas2": None if position_covariance is None else float(position_covariance[0, 0]),
                "gaia_pos_cov_east_north_mas2": None if position_covariance is None else float(position_covariance[0, 1]),
                "gaia_pos_cov_north_north_mas2": None if position_covariance is None else float(position_covariance[1, 1]),
                "gaia_pm_cov_east_east_mas2_per_year2": None if motion_covariance is None else float(motion_covariance[0, 0]),
                "gaia_pm_cov_east_north_mas2_per_year2": None if motion_covariance is None else float(motion_covariance[0, 1]),
                "gaia_pm_cov_north_north_mas2_per_year2": None if motion_covariance is None else float(motion_covariance[1, 1]),
                "gaia_pos_pm_cross_east_east_mas2_per_year": None if cross_covariance is None else float(cross_covariance[0, 0]),
                "gaia_pos_pm_cross_east_north_mas2_per_year": None if cross_covariance is None else float(cross_covariance[0, 1]),
                "gaia_pos_pm_cross_north_east_mas2_per_year": None if cross_covariance is None else float(cross_covariance[1, 0]),
                "gaia_pos_pm_cross_north_north_mas2_per_year": None if cross_covariance is None else float(cross_covariance[1, 1]),
                "gaia_pos_cov_j2000_east_east_mas2": None if propagated_covariance is None else float(propagated_covariance[0, 0]),
                "gaia_pos_cov_j2000_east_north_mas2": None if propagated_covariance is None else float(propagated_covariance[0, 1]),
                "gaia_pos_cov_j2000_north_north_mas2": None if propagated_covariance is None else float(propagated_covariance[1, 1]),
                "gaia_ra_error_propagated_approx_mas": sigma_ra,
                "gaia_dec_error_propagated_approx_mas": sigma_dec,
                "separation_at_gaia_reference_epoch_arcsec": raw_sep,
                "separation_after_propagation_to_j2000_arcsec": propagated_sep,
                "proper_motion_applied": pm_applied,
                "candidate_only": True,
                "identity_status": "NOT_CONFIRMED",
            }
            local.append(item)
        local.sort(key=lambda item: item["separation_after_propagation_to_j2000_arcsec"])
        for rank, item in enumerate(local, start=1):
            item["candidate_rank"] = rank
            candidates.append(item)
        distances = [item["separation_after_propagation_to_j2000_arcsec"] for item in local]
        n1 = sum(value <= 1.0 for value in distances)
        n2 = sum(value <= 2.0 for value in distances)
        n5 = sum(value <= 5.0 for value in distances)
        if n1 > 1:
            status = "MULTIPLE_CANDIDATES_WITHIN_1_ARCSEC"
        elif n1 == 1:
            status = "SINGLE_CANDIDATE_WITHIN_1_ARCSEC"
        elif n2 > 1:
            status = "MULTIPLE_CANDIDATES_WITHIN_2_ARCSEC"
        elif n2 == 1:
            status = "SINGLE_CANDIDATE_WITHIN_2_ARCSEC"
        elif n5 == 0:
            status = "NO_CANDIDATE_WITHIN_5_ARCSEC"
        else:
            status = "ONLY_WIDER_CANDIDATES"
        summaries.append({
            "source_id": source["source_id"],
            "source_class": source["source_class"],
            "gaia_candidates_within_search_radius": len(local),
            "gaia_candidates_within_1_arcsec": n1,
            "gaia_candidates_within_2_arcsec": n2,
            "gaia_candidates_within_5_arcsec": n5,
            "nearest_gaia_source_id": None if not local else local[0]["gaia_source_id"],
            "nearest_separation_after_propagation_arcsec": None if not local else distances[0],
            "second_nearest_separation_after_propagation_arcsec": None if len(local) < 2 else distances[1],
            "positional_candidate_status": status,
            "identity_status": "NOT_CONFIRMED",
        })
    return pd.DataFrame(candidates), pd.DataFrame(summaries)


def download_candidate_csv(sample: dict[str, Any]) -> tuple[pd.DataFrame, str, str]:
    artifact_id = int(sample["source_sample_artifact_id"])
    expected_archive_sha = sample["source_sample_artifact_sha256"]
    expected_csv_sha = sample["candidate_csv_sha256"]
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GITHUB_TOKEN is required to retrieve the pinned source artifact.")
    url = (
        "https://api.github.com/repos/saeed92m/ztf-classifier/actions/"
        f"artifacts/{artifact_id}/zip"
    )
    response = requests.get(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "ztf-classifier-phase-alpha/1.0",
        },
        timeout=180,
    )
    response.raise_for_status()
    archive_bytes = response.content
    archive_sha = hashlib.sha256(archive_bytes).hexdigest()
    if archive_sha != expected_archive_sha:
        raise ValueError(
            f"Source artifact SHA-256 mismatch: expected {expected_archive_sha}, got {archive_sha}."
        )
    with zipfile.ZipFile(io.BytesIO(archive_bytes)) as archive:
        csv_bytes = archive.read(sample["candidate_csv_path"])
    csv_sha = hashlib.sha256(csv_bytes).hexdigest()
    if csv_sha != expected_csv_sha:
        raise ValueError(
            f"Candidate CSV SHA-256 mismatch: expected {expected_csv_sha}, got {csv_sha}."
        )
    frame = pd.read_csv(io.BytesIO(csv_bytes))
    return frame, archive_sha, csv_sha


def build_three_way_association(
    candidate_frame: pd.DataFrame,
    gaia_candidates: pd.DataFrame,
    gaia_summary: pd.DataFrame,
    expected_oid_rows: int = 129,
    expected_source_count: int = 41,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    required = {
        "source_id", "source_class", "dr24_oid", "dr24_ra_deg",
        "dr24_dec_deg", "filtercode", "separation_arcsec", "ngoodobsrel",
    }
    missing = sorted(required - set(candidate_frame.columns))
    if missing:
        raise ValueError("DR24 candidate table missing columns: " + ", ".join(missing))
    selected = candidate_frame[
        candidate_frame["filtercode"].isin(["zg", "zr"])
        & (pd.to_numeric(candidate_frame["separation_arcsec"], errors="coerce") <= 1.0)
        & (pd.to_numeric(candidate_frame["ngoodobsrel"], errors="coerce") > 0)
    ].copy()
    if (
        len(selected) != expected_oid_rows
        or selected["dr24_oid"].nunique() != expected_oid_rows
        or selected["source_id"].nunique() != expected_source_count
    ):
        raise ValueError(
            "Pinned DR24 candidate selection changed: expected the configured row, OID and source counts; "
            f"got {len(selected)} rows, {selected['dr24_oid'].nunique()} OIDs and "
            f"{selected['source_id'].nunique()} sources."
        )

    summary_lookup = gaia_summary.set_index("source_id").to_dict(orient="index")
    gaia_by_source = {
        source_id: group.sort_values(
            "separation_after_propagation_to_j2000_arcsec"
        )
        for source_id, group in gaia_candidates.groupby("source_id", sort=False)
    }
    output_rows = []
    for row in selected.to_dict(orient="records"):
        source_id = row["source_id"]
        gaia_info = summary_lookup.get(source_id, {})
        local_gaia = gaia_by_source.get(source_id, pd.DataFrame())
        within_one = (
            local_gaia[
                local_gaia["separation_after_propagation_to_j2000_arcsec"] <= 1.0
            ]
            if not local_gaia.empty
            else pd.DataFrame()
        )
        item = dict(row)
        item.update({
            "gaia_candidates_within_1_arcsec": int(
                gaia_info.get("gaia_candidates_within_1_arcsec", 0)
            ),
            "gaia_positional_status": gaia_info.get(
                "positional_candidate_status", "NO_GAIA_CANDIDATE"
            ),
            "gaia_source_id_used_for_position_check": None,
            "gaia_j2000_separation_to_dr24_oid_arcsec": None,
            "three_way_positional_status": "GAIA_ASSOCIATION_UNRESOLVED",
            "physical_identity_confirmed": False,
        })
        if len(within_one) == 1:
            gaia_row = within_one.iloc[0]
            item["gaia_source_id_used_for_position_check"] = int(
                gaia_row["gaia_source_id"]
            )
            item["gaia_j2000_separation_to_dr24_oid_arcsec"] = angular_separation_arcsec(
                float(row["dr24_ra_deg"]),
                float(row["dr24_dec_deg"]),
                float(gaia_row["gaia_ra_j2000_deg"]),
                float(gaia_row["gaia_dec_j2000_deg"]),
            )
            distance = item["gaia_j2000_separation_to_dr24_oid_arcsec"]
            if distance <= 1.0:
                status = "THREE_WAY_POSITIONAL_CONSISTENCY_WITHIN_1_ARCSEC"
            elif distance <= 2.0:
                status = "THREE_WAY_POSITIONAL_CONSISTENCY_WITHIN_2_ARCSEC"
            elif distance <= 5.0:
                status = "THREE_WAY_POSITIONAL_CONSISTENCY_WITHIN_5_ARCSEC"
            else:
                status = "DR24_GAIA_POSITION_DIFFERENCE_OVER_5_ARCSEC"
            item["three_way_positional_status"] = status
        elif len(within_one) > 1:
            item["three_way_positional_status"] = "AMBIGUOUS_MULTIPLE_GAIA_CANDIDATES"
        elif gaia_info.get("positional_candidate_status") == "NO_CANDIDATE_WITHIN_5_ARCSEC":
            item["three_way_positional_status"] = "NO_GAIA_CANDIDATE_WITHIN_5_ARCSEC"
        else:
            item["three_way_positional_status"] = "NO_UNIQUE_GAIA_CANDIDATE_WITHIN_1_ARCSEC"
        output_rows.append(item)

    result = pd.DataFrame(output_rows)
    summaries = []
    for source_id, group in result.groupby("source_id", sort=True):
        gaia_info = summary_lookup.get(source_id, {})
        distances = pd.to_numeric(
            group["gaia_j2000_separation_to_dr24_oid_arcsec"], errors="coerce"
        ).dropna()
        summaries.append({
            "source_id": source_id,
            "source_class": group.iloc[0]["source_class"],
            "dr24_candidate_rows": int(len(group)),
            "dr24_unique_oids": int(group["dr24_oid"].nunique()),
            "gaia_candidates_within_1_arcsec": int(
                gaia_info.get("gaia_candidates_within_1_arcsec", 0)
            ),
            "gaia_positional_status": gaia_info.get(
                "positional_candidate_status", "NO_GAIA_CANDIDATE"
            ),
            "dr24_oids_with_unique_gaia_candidate": int(distances.notna().sum()),
            "dr24_oids_within_1_arcsec_of_gaia_j2000": int((distances <= 1.0).sum()),
            "dr24_oids_within_2_arcsec_of_gaia_j2000": int((distances <= 2.0).sum()),
            "dr24_oids_within_5_arcsec_of_gaia_j2000": int((distances <= 5.0).sum()),
            "median_dr24_gaia_j2000_separation_arcsec": (
                None if distances.empty else float(distances.median())
            ),
            "maximum_dr24_gaia_j2000_separation_arcsec": (
                None if distances.empty else float(distances.max())
            ),
            "physical_identity_confirmed": False,
            "epoch_limit": "DR24 object-position epoch is not established by this candidate table; this is a positional consistency diagnostic only.",
        })
    return result, pd.DataFrame(summaries)


def run(sample_path: Path, output_dir: Path) -> dict[str, Any]:
    sample = json.loads(sample_path.read_text(encoding="utf-8"))
    if sample.get("schema_version") != "asassn-41-gaia-crossmatch-sample-v1":
        raise ValueError("Unsupported Gaia cross-match sample schema.")
    sources = sample.get("sources", [])
    if len(sources) != 41 or len({item["source_id"] for item in sources}) != 41:
        raise ValueError("Expected exactly 41 unique source IDs.")
    radius = float(sample["search_radius_arcsec"])
    if not 1.0 <= radius <= 60.0:
        raise ValueError("Search radius must be between 1 and 60 arcsec.")

    candidate_frame, artifact_sha, candidate_csv_sha = download_candidate_csv(sample)
    adql = build_adql(sources, radius)
    gaia, query_attempts, query_http_statuses = query_gaia(adql)
    candidates, summaries = match_sources(sources, gaia, radius)
    triad_candidates, triad_summaries = build_three_way_association(
        candidate_frame, candidates, summaries
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    candidates_path = output_dir / "gaia_dr4_epoch2000_candidates.csv"
    summaries_path = output_dir / "gaia_dr4_epoch2000_match_summary.csv"
    triad_candidates_path = output_dir / "dr24_oid_gaia_three_way_candidates.csv"
    triad_summaries_path = output_dir / "dr24_oid_gaia_three_way_summary.csv"
    adql_path = output_dir / "gaia_dr4_crossmatch.adql"
    candidates.to_csv(candidates_path, index=False, lineterminator="\n")
    summaries.to_csv(summaries_path, index=False, lineterminator="\n")
    triad_candidates.to_csv(triad_candidates_path, index=False, lineterminator="\n")
    triad_summaries.to_csv(triad_summaries_path, index=False, lineterminator="\n")
    adql_path.write_text(adql + "\n", encoding="utf-8")

    report = {
        "schema_version": "gaia-dr4-epoch-aware-crossmatch-v3",
        "retrieved_at_utc": datetime.now(UTC).isoformat(),
        "source_sample": sample,
        "source_sample_sha256": sha256_file(sample_path),
        "source_candidate_artifact": {
            "artifact_id": sample["source_sample_artifact_id"],
            "archive_sha256": artifact_sha,
            "candidate_csv_path": sample["candidate_csv_path"],
            "candidate_csv_sha256": candidate_csv_sha,
            "selected_rows": int(len(triad_candidates)),
            "distinct_dr24_oids": int(triad_candidates["dr24_oid"].nunique()),
            "distinct_asassn_sources": int(triad_candidates["source_id"].nunique()),
        },
        "gaia_release": GAIA_RELEASE,
        "gaia_license": GAIA_LICENSE,
        "gaia_reference_epoch_scale": "TCB",
        "target_epoch": {"julian_year": 2000.0, "scale": "TT"},
        "source_coordinate_provenance": {
            "coordinate_epoch": "J2000.0",
            "coordinate_epoch_scale": "TT",
            "coordinate_origin": "Pinned sample RA/Dec values reproduce the coordinate tokens in the ASASSN-V designation; canonical catalogue astrometric positions are not supplied in this sample.",
            "measurement_uncertainty_status": "NOT_PROVIDED",
            "designation_precision": {
                "right_ascension_seconds_of_time": 0.01,
                "declination_arcsec": 0.1,
                "precision_is_measurement_uncertainty": False
            }
        },
        "gaia_schema_url": "https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_main_source_catalogue/ssec_dm_gaia_source.html",
        "gaia_covariance_method": "full_4_parameter_position_proper_motion_covariance_with_cross_terms",
        "gaia_attribution": "Gaia Collaboration, Gaia DR4; ESA/Gaia; use under CC BY-NC 3.0 IGO terms.",
        "tap_endpoint": GAIA_TAP,
        "query_sha256": hashlib.sha256(adql.encode("utf-8")).hexdigest(),
        "query_attempts": query_attempts,
        "query_http_statuses": query_http_statuses,
        "query_rows": int(len(gaia)),
        "gaia_candidate_rows": int(len(candidates)),
        "gaia_source_rows": int(len(summaries)),
        "dr24_oid_candidate_rows": int(len(triad_candidates)),
        "three_way_source_rows": int(len(triad_summaries)),
        "proper_motion_propagation": "Gaia DR4 TCB astrometry propagated from each row's TCB ref_epoch to conventional J2000.0 TT with Astropy SkyCoord.apply_space_motion when both PM components are present.",
        "uncertainty_note": "Gaia J2000 positional covariance uses the published DR4 alpha-star/declination/proper-motion covariance block, including cross terms where complete. Parallax, radial velocity and perspective acceleration are not included. ASAS-SN source-position uncertainties and the DR24 OID position epoch remain unavailable.",
        "identity_limit": "All associations are positional candidates only. DR24 object-position epoch is not established by the candidate table. No source is assigned a confirmed physical identity. The 30-arcsec search radius can miss extreme proper-motion objects.",
        "classifier_labels_used": False,
        "outputs": {},
    }
    for path in (
        candidates_path,
        summaries_path,
        triad_candidates_path,
        triad_summaries_path,
        adql_path,
    ):
        report["outputs"][path.name] = {
            "size_bytes": path.stat().st_size,
            "sha256": sha256_file(path),
        }
    manifest_path = output_dir / "gaia_dr4_crossmatch_manifest.json"
    manifest_path.write_text(
        json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    report = run(args.sample, args.output_dir)
    print(
        f"source_rows={report['three_way_source_rows']} "
        f"gaia_source_rows={report['gaia_source_rows']} "
        f"gaia_rows={report['query_rows']} "
        f"gaia_candidate_rows={report['gaia_candidate_rows']} "
        f"dr24_oid_rows={report['dr24_oid_candidate_rows']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
