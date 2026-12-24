"""Probe external validation sources and record immutable retrieval metadata.

The probe validates source reachability and captures content hashes/metadata.
It does not convert live responses into benchmark truth.
"""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from ztf_classifier.validation.sources import SOURCES

# Only sources approved by the active Park prerelease scope are probed.
# Dataset acquisition and all other source families remain outside this workflow.
PROBES = {
    "ztf_dr24_source_subset": (
        "https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/dr24/"
    ),
    "alerce_reference": "https://tap.alerce.online/tap/capabilities",
}
MAX_RESPONSE_BYTES = 5 * 1024 * 1024


class _SameHostHTTPSRedirectHandler(HTTPRedirectHandler):
    """Allow HTTPS redirects only when they remain on the configured host."""

    def __init__(self, expected_hostname: str) -> None:
        super().__init__()
        self.expected_hostname = expected_hostname.lower()

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        """Reject an unsafe redirect before urllib sends a request to its target."""
        target = urlsplit(newurl)
        if (
            target.scheme != "https"
            or target.hostname is None
            or target.hostname.lower() != self.expected_hostname
            or target.username is not None
            or target.password is not None
            or target.port not in {None, 443}
        ):
            raise ValueError("source probe redirect left the configured HTTPS host")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url: str, timeout: int = 30) -> tuple[int, bytes, str]:
    """Fetch a bounded response and reject unsafe redirects before following them."""
    expected = urlsplit(url)
    if (
        expected.scheme != "https"
        or not expected.hostname
        or expected.username is not None
        or expected.password is not None
        or expected.port not in {None, 443}
    ):
        raise ValueError("source probes require a configured HTTPS URL")

    request = Request(
        url, headers={"User-Agent": "ztf-classifier-scientific-validation/1"}
    )
    opener = build_opener(_SameHostHTTPSRedirectHandler(expected.hostname))
    with opener.open(request, timeout=timeout) as response:
        final = urlsplit(response.geturl())
        if (
            final.scheme != "https"
            or final.hostname is None
            or final.hostname.lower() != expected.hostname.lower()
            or final.username is not None
            or final.password is not None
            or final.port not in {None, 443}
        ):
            raise ValueError("source probe redirect left the configured HTTPS host")
        payload = response.read(MAX_RESPONSE_BYTES + 1)
        if len(payload) > MAX_RESPONSE_BYTES:
            raise ValueError(
                f"source probe response exceeds the {MAX_RESPONSE_BYTES}-byte limit"
            )
        content_type = response.headers.get("Content-Type", "")
        return response.status, payload, content_type


def run(output: str | Path, fetcher=fetch) -> dict[str, object]:
    retrieved_at = datetime.now(UTC).isoformat()
    results: list[dict[str, object]] = []

    for source in SOURCES:
        url = PROBES.get(source.source_id)
        if url is None:
            continue

        try:
            status, payload, content_type = fetcher(url)
            results.append(
                {
                    "source_id": source.source_id,
                    "status": "REACHABLE" if status == 200 else "HTTP_ERROR",
                    "http_status": status,
                    "content_type": content_type,
                    "bytes": len(payload),
                    "sha256": hashlib.sha256(payload).hexdigest(),
                    "probe_url": url,
                    "version": source.version,
                }
            )
        except (
            OSError,
            URLError,
            ValueError,
            RuntimeError,
        ) as exc:  # pragma: no cover - network-dependent
            results.append(
                {
                    "source_id": source.source_id,
                    "status": "UNREACHABLE",
                    "probe_url": url,
                    "version": source.version,
                    "error": f"{type(exc).__name__}: {exc}",
                }
            )

    report = {
        "retrieved_at": retrieved_at,
        "active_source_ids": list(PROBES),
        "scientific_interpretation": (
            "Reachability and response hashes are provenance evidence only; "
            "they do not constitute benchmark validation or ground truth."
        ),
        "sources": results,
    }
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(report, indent=2, sort_keys=True) + "\n"
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as stream:
            temporary_path = Path(stream.name)
            stream.write(serialized)
        temporary_path.replace(path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
    return report


if __name__ == "__main__":
    target = (
        sys.argv[1]
        if len(sys.argv) > 1
        else "reports/scientific_validation/source_probe.json"
    )
    result = run(target)
    print(f"source_probe={target}")
    print(f"sources={len(result['sources'])}")
