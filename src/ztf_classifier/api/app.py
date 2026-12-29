"""FastAPI boundary for the production inference application service."""

from __future__ import annotations

import hashlib
import json
import logging
import platform
import secrets
import tempfile
from datetime import UTC, datetime
from functools import lru_cache
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from threading import Lock
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request as UrlRequest
from urllib.request import urlopen
from uuid import uuid4

import pandas as pd
from alerce.core import Alerce
from fastapi import BackgroundTasks, FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.background import BackgroundTask

from ztf_classifier.api.config import ApiSettings
from ztf_classifier.api.errors import ApiContractError
from ztf_classifier.api.schemas import (
    AnalysisJobListResponse,
    AnalysisJobRequest,
    AnalysisJobResponse,
    ApplicationSettingsRequest,
    DR24FeatureAnalysisResponse,
    DR24LightcurveBatchRequest,
    ErrorResponse,
    FeatureBackendListResponse,
    FeatureBackendResponse,
    ModelResponse,
    ObjectAnalysisRequest,
    ObjectAnalysisResponse,
    ObjectObservationResponse,
    ObservationResponse,
    PredictionItem,
    PredictionRequest,
    PredictionResponse,
    ScientificCatalogResponse,
    ScientificResultResponse,
    ScientificValidationResponse,
    ServiceStatusResponse,
)
from ztf_classifier.application.errors import (
    ApplicationInferenceError,
    ApplicationInputError,
)
from ztf_classifier.application.observations import ObservationService
from ztf_classifier.application.service import ApplicationService
from ztf_classifier.application.state import ApplicationSettings, ApplicationStateStore
from ztf_classifier.application.workspaces import (
    WorkspaceConflictError,
    WorkspaceError,
    WorkspaceNotFoundError,
    WorkspaceStore,
)
from ztf_classifier.catalog import ScientificCatalogService
from ztf_classifier.features import (
    ScientificFeatureEngine,
    build_dr24_feature_parameters,
)
from ztf_classifier.jobs.executor import SourceBackedAnalysisExecutor
from ztf_classifier.jobs.store import JobStore
from ztf_classifier.models.classes import MODEL_CLASSES
from ztf_classifier.models.registry import (
    FilesystemModelRegistry,
    ModelNotFoundError,
)
from ztf_classifier.reporting import ScientificReportService
from ztf_classifier.results import ScientificResultStore
from ztf_classifier.validation.gate import evaluate_release_gate

API_VERSION = "v1"
LOGGER = logging.getLogger(__name__)


def _runtime_processor_description() -> str:
    """Return a best-effort processor model without requiring platform-specific tools."""
    if platform.system() == "Linux":
        try:
            for line in Path("/proc/cpuinfo").read_text(encoding="utf-8").splitlines():
                if line.lower().startswith("model name"):
                    return line.split(":", maxsplit=1)[1].strip()
        except OSError:
            pass
    return platform.processor() or platform.uname().processor or "UNKNOWN"


@lru_cache(maxsize=1)
def _dr24_runtime_provenance() -> dict[str, Any]:
    """Return the numerical and source-access runtime for DR24 feature outputs."""
    package_names = (
        "numpy",
        "pandas",
        "scipy",
        "astropy",
        "astropy-iers-data",
        "lsdb",
        "hats",
        "s3fs",
    )
    packages: dict[str, str] = {}
    for package_name in package_names:
        try:
            packages[package_name] = version(package_name)
        except PackageNotFoundError:
            packages[package_name] = "NOT_INSTALLED"
    return {
        "python_version": platform.python_version(),
        "python_implementation": platform.python_implementation(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": _runtime_processor_description(),
        "os_name": platform.system(),
        "packages": packages,
    }


def _error_response(
    error: ApiContractError,
    *,
    request_id: str | None = None,
) -> JSONResponse:
    """Build the stable JSON error envelope."""
    payload = ErrorResponse(
        code=error.code,
        message=error.message,
        request_id=request_id,
        details=error.details,
    )
    return JSONResponse(
        status_code=error.status_code,
        content=payload.model_dump(),
    )


def _apply_security_headers(response: Response) -> Response:
    """Apply safe defaults to local API and static Workbench responses."""
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Frame-Options"] = "DENY"
    return response


def _registry(settings: ApiSettings) -> FilesystemModelRegistry:
    """Resolve the configured server-side registry."""
    if settings.registry_dir is None:
        raise ApiContractError(
            "model_not_configured",
            "No model registry is configured for this API instance.",
            status_code=503,
        )
    try:
        return FilesystemModelRegistry(settings.registry_dir)
    except (FileNotFoundError, ValueError) as exc:
        raise ApiContractError(
            "model_registry_unavailable",
            "The configured model registry is unavailable.",
            status_code=503,
        ) from exc


def _resolve_model_version(
    requested: str | None,
    settings: ApiSettings,
) -> str:
    """Resolve an explicit request model or the server default."""
    if settings.registry_dir is None:
        raise ApiContractError(
            "model_not_configured",
            "No model registry is configured for this API instance.",
            status_code=503,
        )
    version = requested or settings.default_model_version
    if not version:
        raise ApiContractError(
            "model_version_required",
            "model_version is required unless a server default is configured.",
            status_code=400,
        )
    return version


def _ensure_registered_model(
    model_version: str,
    settings: ApiSettings,
) -> tuple[FilesystemModelRegistry, Any]:
    """Resolve a model without accepting client filesystem paths."""
    registry = _registry(settings)
    try:
        return registry, registry.get(model_version)
    except ModelNotFoundError as exc:
        raise ApiContractError(
            "model_not_found",
            f"Model version is not registered: {model_version}",
            status_code=404,
        ) from exc


def _serialize_prediction(
    dataset: pd.DataFrame,
    response: Any,
) -> PredictionResponse:
    """Translate the domain/application result into JSON-safe API data."""
    result = response.result
    probabilities = (
        result.calibrated_probabilities
        if result.has_calibration
        else result.raw_probabilities
    )
    if probabilities is None:
        raise ApiContractError(
            "inference_result_invalid",
            "Prediction result does not contain probabilities.",
            status_code=500,
        )

    items: list[PredictionItem] = []
    for row_index in range(result.sample_count):
        oid = None
        if "oid" in dataset.columns:
            oid = str(dataset.iloc[row_index]["oid"])

        conformal: list[dict[str, Any]] = []
        if result.conformal is not None:
            for diagnostic in result.conformal.results:
                conformal.append(
                    {
                        "alpha": float(diagnostic.alpha),
                        "threshold": float(diagnostic.threshold),
                        "prediction_set": diagnostic.prediction_set_labels[
                            row_index
                        ].split("|")
                        if diagnostic.prediction_set_labels[row_index]
                        else [],
                        "prediction_set_size": int(
                            diagnostic.prediction_sets[row_index].sum()
                        ),
                    }
                )

        scientific_anomaly: dict[str, Any] | None = None
        if result.scientific_anomaly is not None:
            anomaly = result.scientific_anomaly
            scientific_anomaly = {
                "status": anomaly.status,
                "method": anomaly.method,
                "evidence_version": anomaly.evidence_version,
                "score": (
                    float(anomaly.score[row_index])
                    if anomaly.score is not None
                    else None
                ),
                "flag": (
                    bool(anomaly.flags[row_index])
                    if anomaly.flags is not None
                    else None
                ),
            }

        ood: dict[str, Any] | None = None
        if result.ood is not None:
            ood = {
                "anomaly_score": float(result.ood.anomaly_score[row_index]),
                "normality_score": float(result.ood.normality_score[row_index]),
                "anomaly_percentile": float(result.ood.anomaly_percentile[row_index]),
                "isolation_forest_label": int(
                    result.ood.isolation_forest_label[row_index]
                ),
                "anomaly_rank": int(result.ood.anomaly_rank[row_index]),
                "is_top_1pct_anomaly": bool(result.ood.is_top_1pct_anomaly[row_index]),
                "is_top_5pct_anomaly": bool(result.ood.is_top_5pct_anomaly[row_index]),
                "is_top_10pct_anomaly": bool(
                    result.ood.is_top_10pct_anomaly[row_index]
                ),
            }

        items.append(
            PredictionItem(
                oid=oid,
                predicted_class=result.top1_labels[row_index],
                predicted_class_index=int(result.top1_class_indices[row_index]),
                probabilities={
                    class_name: float(probabilities[row_index, class_index])
                    for class_index, class_name in enumerate(MODEL_CLASSES)
                },
                conformal=conformal,
                ood=ood,
                scientific_anomaly=scientific_anomaly,
            )
        )

    return PredictionResponse(
        model_version=response.model_version,
        model_family=response.model_family,
        sample_count=result.sample_count,
        predictions=items,
        diagnostics={
            "calibration": result.calibration_status,
            "conformal": result.conformal_status,
            "ood": result.ood_status,
            "scientific_anomaly": result.scientific_anomaly_status,
        },
        provenance=result_provenance(response),
        warnings=list(result.warnings),
    )


def result_provenance(response: Any) -> dict[str, Any]:
    """Serialize model provenance without exposing filesystem internals."""
    provenance = response.provenance.to_dict()
    for section in ("dataset", "feature_schema", "model_configuration", "calibration"):
        value = provenance.get(section)
        if isinstance(value, dict):
            value.pop("path", None)
            value.pop("source_path", None)
    return provenance


def create_app(
    settings: ApiSettings | None = None,
    application_service: ApplicationService | None = None,
    observation_service: ObservationService | None = None,
    analysis_executor: SourceBackedAnalysisExecutor | None = None,
    feature_engine: ScientificFeatureEngine | None = None,
    *,
    docs_enabled: bool = True,
) -> FastAPI:
    """Create the production API application."""
    api_settings = settings or ApiSettings.from_environment()
    service = application_service or ApplicationService()
    observations = observation_service or ObservationService(
        client=Alerce(),
        cache_dir=api_settings.observation_cache_dir,
    )

    app = FastAPI(
        title="ZTF Classifier API",
        version="1.0",
        description="Versioned scientific inference boundary for the ZTF Classifier platform.",
        docs_url="/docs" if docs_enabled else None,
        redoc_url="/redoc" if docs_enabled else None,
        openapi_url="/openapi.json" if docs_enabled else None,
    )
    app.state.settings = api_settings
    app.state.application_service = service
    source_probe_run_lock = Lock()
    source_probe_state_lock = Lock()
    source_probe_status_path = (
        api_settings.scientific_evidence_dir / "source_probe_status.json"
    )

    def _persist_source_probe_state(state: dict[str, Any]) -> None:
        source_probe_status_path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=source_probe_status_path.parent,
                prefix=f".{source_probe_status_path.name}.",
                suffix=".tmp",
                delete=False,
            ) as stream:
                temporary_path = Path(stream.name)
                json.dump(state, stream, indent=2, sort_keys=True)
                stream.write("\n")
            temporary_path.replace(source_probe_status_path)
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)

    def _load_source_probe_state() -> dict[str, Any]:
        if not source_probe_status_path.is_file():
            return {"status": "NOT_RUN", "job_id": None}
        try:
            loaded = json.loads(source_probe_status_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {
                "status": "INVALID_EVIDENCE",
                "job_id": None,
                "error_code": "invalid_source_probe_status",
            }
        allowed = {
            "NOT_RUN",
            "QUEUED",
            "RUNNING",
            "SUCCEEDED",
            "FAILED",
            "INTERRUPTED",
            "INVALID_EVIDENCE",
        }
        if not isinstance(loaded, dict) or loaded.get("status") not in allowed:
            return {
                "status": "INVALID_EVIDENCE",
                "job_id": None,
                "error_code": "invalid_source_probe_status",
            }
        if loaded["status"] in {"QUEUED", "RUNNING"}:
            loaded.update(
                {
                    "status": "INTERRUPTED",
                    "error_code": "source_probe_interrupted_by_restart",
                    "updated_at_utc": datetime.now(UTC).isoformat(),
                }
            )
            _persist_source_probe_state(loaded)
        return loaded

    source_probe_state: dict[str, Any] = _load_source_probe_state()
    settings_store = ApplicationStateStore(api_settings.application_state_path)
    workspace_store = WorkspaceStore(
        api_settings.application_state_path.parent / "workspaces",
        settings_store,
    )
    jobs = JobStore(api_settings.job_store_path)
    results = ScientificResultStore(api_settings.result_store_path)
    catalog = ScientificCatalogService(results)
    reports = ScientificReportService()
    selected_feature_engine = feature_engine or ScientificFeatureEngine()
    executor = analysis_executor or SourceBackedAnalysisExecutor(
        api_settings,
        observation_service=observations,
        application_service=service,
        feature_engine=selected_feature_engine,
    )

    static_dir = Path(__file__).resolve().parents[1] / "web" / "static"
    if static_dir.is_dir():
        app.mount(
            "/workbench",
            StaticFiles(directory=static_dir, html=True),
            name="workbench",
        )

    @app.middleware("http")
    async def security_and_request_id_middleware(
        request: Request,
        call_next,
    ) -> JSONResponse:
        """Apply optional API-key protection and a stable request ID boundary."""
        request_id = request.headers.get("X-Request-ID") or str(uuid4())
        request.state.request_id = request_id
        if api_settings.api_key and request.url.path.startswith("/v1/"):
            authorization = request.headers.get("Authorization", "")
            expected = f"Bearer {api_settings.api_key}"
            if not secrets.compare_digest(authorization, expected):
                response = _error_response(
                    ApiContractError(
                        "authentication_required",
                        "Valid API credentials are required.",
                        status_code=401,
                    ),
                    request_id=request_id,
                )
                response.headers["WWW-Authenticate"] = "Bearer"
                response.headers["X-Request-ID"] = request_id
                return _apply_security_headers(response)
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return _apply_security_headers(response)

    @app.exception_handler(ApiContractError)
    async def api_contract_error_handler(
        request: Request,
        exc: ApiContractError,
    ) -> JSONResponse:
        request_id = getattr(request.state, "request_id", None) or request.headers.get(
            "X-Request-ID"
        )
        return _error_response(exc, request_id=request_id)

    @app.exception_handler(Exception)
    async def unexpected_error_handler(
        request: Request,
        exc: Exception,
    ) -> JSONResponse:
        """Return a safe error envelope for unexpected server failures."""
        return _error_response(
            ApiContractError(
                "internal_server_error",
                "The API could not complete the request.",
                status_code=500,
            ),
            request_id=getattr(request.state, "request_id", None)
            or request.headers.get("X-Request-ID"),
        )

    @app.exception_handler(RequestValidationError)
    async def request_validation_error_handler(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        details = [
            {
                "location": list(error.get("loc", ())),
                "message": error.get("msg", "Invalid request."),
                "type": error.get("type", "validation_error"),
            }
            for error in exc.errors()
        ]
        return _error_response(
            ApiContractError(
                "request_validation_failed",
                "Request validation failed.",
                status_code=422,
                details=details,
            ),
            request_id=getattr(request.state, "request_id", None)
            or request.headers.get("X-Request-ID"),
        )

    @app.get(
        "/health",
        response_model=ServiceStatusResponse,
        tags=["system"],
    )
    def health() -> ServiceStatusResponse:
        """Return process-level liveness."""
        return ServiceStatusResponse(status="ok")

    @app.get("/v1/system-core", tags=["system"])
    def system_core() -> dict[str, Any]:
        """Return read-only hardware telemetry for the local desktop UI."""
        from ztf_classifier.api.system_core import collect_system_core

        return collect_system_core()

    def _desktop_release_candidates(channel: str) -> list[dict[str, Any]]:
        """Fetch official GitHub releases and return Windows installer metadata."""
        if channel not in {"stable", "preview"}:
            raise ApiContractError(
                "desktop_update_channel_invalid",
                "Update channel must be stable or preview.",
                status_code=422,
            )
        request = UrlRequest(
            "https://api.github.com/repos/saeed92m/ztf-classifier/releases?per_page=50",
            headers={
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "ZTF-Classifier-Desktop-Updater",
            },
        )
        try:
            with urlopen(request, timeout=20) as response:
                payload = json.loads(response.read())
        except (HTTPError, URLError, TimeoutError, OSError, ValueError) as exc:
            raise ApiContractError(
                "desktop_release_service_unavailable",
                "Official GitHub Releases could not be reached.",
                status_code=502,
            ) from exc
        if not isinstance(payload, list):
            raise ApiContractError(
                "desktop_release_response_invalid",
                "GitHub returned an invalid release list.",
                status_code=502,
            )
        candidates: list[dict[str, Any]] = []
        for release in payload:
            if not isinstance(release, dict) or release.get("draft"):
                continue
            if bool(release.get("prerelease")) != (channel == "preview"):
                continue
            for asset in release.get("assets", []):
                if not isinstance(asset, dict):
                    continue
                name = asset.get("name")
                digest = asset.get("digest")
                url = asset.get("browser_download_url")
                size = asset.get("size")
                if (
                    not isinstance(name, str)
                    or not name.lower().endswith("-setup.exe")
                    or not isinstance(digest, str)
                    or len(digest) != 71
                    or not digest.lower().startswith("sha256:")
                    or any(
                        char not in "0123456789abcdef" for char in digest[7:].lower()
                    )
                    or not isinstance(size, int)
                    or size <= 0
                    or size > 512 * 1024 * 1024
                    or not isinstance(url, str)
                ):
                    continue
                parsed = urlsplit(url)
                if (
                    parsed.scheme != "https"
                    or parsed.hostname != "github.com"
                    or parsed.username is not None
                    or parsed.password is not None
                    or not parsed.path.startswith(
                        "/saeed92m/ztf-classifier/releases/download/"
                    )
                ):
                    continue
                candidates.append(
                    {
                        "tag_name": str(release.get("tag_name", "")),
                        "published_at": release.get("published_at"),
                        "body": str(release.get("body") or "")[:12000],
                        "name": name,
                        "size": size,
                        "digest": digest.lower(),
                        "download_url": url,
                    }
                )
        candidates.sort(
            key=lambda item: str(item.get("published_at") or ""),
            reverse=True,
        )
        return candidates

    @app.get("/v1/desktop/releases", tags=["desktop-updates"])
    def list_desktop_releases(
        channel: str = Query(default="stable"),
    ) -> dict[str, Any]:
        """Return the newest published installer for the selected channel."""
        candidates = _desktop_release_candidates(channel)
        release = candidates[0].copy() if candidates else None
        if release is not None:
            release.pop("download_url", None)
        return {"channel": channel, "release": release}

    @app.get("/v1/desktop/releases/{tag}/installer", tags=["desktop-updates"])
    def download_desktop_installer(tag: str) -> FileResponse:
        """Download and verify an official installer before returning it."""
        if (
            not tag
            or len(tag) > 100
            or any(
                char
                not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-"
                for char in tag
            )
        ):
            raise ApiContractError(
                "desktop_release_tag_invalid",
                "Release tag is invalid.",
                status_code=422,
            )
        matches = [
            item
            for item in _desktop_release_candidates("stable")
            if item["tag_name"] == tag
        ]
        if not matches:
            matches = [
                item
                for item in _desktop_release_candidates("preview")
                if item["tag_name"] == tag
            ]
        if not matches:
            raise ApiContractError(
                "desktop_release_not_found",
                "The requested published Windows installer was not found.",
                status_code=404,
            )
        asset = matches[0]
        temp_path: Path | None = None
        digest = hashlib.sha256()
        received = 0
        try:
            request = UrlRequest(
                asset["download_url"],
                headers={"User-Agent": "ZTF-Classifier-Desktop-Updater"},
            )
            with urlopen(request, timeout=60) as response:
                final_url = urlsplit(response.geturl())
                if (
                    final_url.scheme != "https"
                    or final_url.hostname
                    not in {
                        "github.com",
                        "release-assets.githubusercontent.com",
                    }
                    or final_url.username is not None
                    or final_url.password is not None
                    or final_url.port not in {None, 443}
                ):
                    raise ApiContractError(
                        "desktop_installer_host_invalid",
                        "GitHub redirected the installer to an untrusted host.",
                        status_code=502,
                    )
                with tempfile.NamedTemporaryFile(
                    prefix="ztf-classifier-update-",
                    suffix=".exe",
                    delete=False,
                ) as output:
                    temp_path = Path(output.name)
                    while True:
                        chunk = response.read(1024 * 1024)
                        if not chunk:
                            break
                        received += len(chunk)
                        if received > asset["size"] or received > 512 * 1024 * 1024:
                            raise ApiContractError(
                                "desktop_installer_size_invalid",
                                "Downloaded installer exceeds the published asset size.",
                                status_code=502,
                            )
                        digest.update(chunk)
                        output.write(chunk)
            if received != asset["size"]:
                raise ApiContractError(
                    "desktop_installer_size_mismatch",
                    "Downloaded installer size does not match GitHub metadata.",
                    status_code=502,
                )
            if "sha256:" + digest.hexdigest() != asset["digest"]:
                raise ApiContractError(
                    "desktop_installer_digest_mismatch",
                    "Downloaded installer failed SHA-256 verification.",
                    status_code=502,
                )
            return FileResponse(
                temp_path,
                media_type="application/vnd.microsoft.portable-executable",
                filename=asset["name"],
                background=BackgroundTask(temp_path.unlink, missing_ok=True),
            )
        except ApiContractError:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)
            raise
        except (HTTPError, URLError, TimeoutError, OSError) as exc:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)
            raise ApiContractError(
                "desktop_installer_download_failed",
                "The official installer could not be downloaded and verified.",
                status_code=502,
            ) from exc

    @app.get(
        "/v1/settings",
        response_model=ApplicationSettingsRequest,
        tags=["application-settings"],
    )
    def get_application_settings() -> ApplicationSettingsRequest:
        """Return persisted non-scientific workbench preferences."""
        try:
            stored = settings_store.load()
        except ApplicationInputError as exc:
            raise ApiContractError(
                "application_settings_unavailable",
                "Saved application settings are invalid or unreadable.",
                status_code=500,
            ) from exc
        return ApplicationSettingsRequest(**stored.__dict__)

    @app.put(
        "/v1/settings",
        response_model=ApplicationSettingsRequest,
        tags=["application-settings"],
    )
    def save_application_settings(
        payload: ApplicationSettingsRequest,
    ) -> ApplicationSettingsRequest:
        """Validate and atomically persist non-scientific workbench preferences."""
        try:
            stored = ApplicationSettings(
                theme=payload.theme,
                workspace_directory=payload.workspace_directory,
                max_import_bytes=payload.max_import_bytes,
                day_start=payload.day_start,
                night_start=payload.night_start,
            )
            settings_store.save(stored)
        except ApplicationInputError as exc:
            raise ApiContractError(
                "application_settings_invalid",
                "Application settings failed validation.",
                status_code=422,
            ) from exc
        return ApplicationSettingsRequest(**stored.__dict__)

    @app.get("/v1/workspaces", tags=["workspaces"])
    def list_workspaces() -> dict[str, Any]:
        """List local workspaces and identify the active workspace."""
        try:
            return workspace_store.list()
        except OSError as exc:
            raise ApiContractError(
                "workspace_list_unavailable",
                "Local workspaces could not be listed.",
                status_code=500,
            ) from exc

    @app.get("/v1/workspaces/active", tags=["workspaces"])
    def get_active_workspace() -> dict[str, Any]:
        """Return the active local workspace, or null when none is active."""
        try:
            return {"workspace": workspace_store.active()}
        except WorkspaceNotFoundError as exc:
            raise ApiContractError(
                "workspace_not_found",
                "The active workspace could not be found.",
                status_code=404,
            ) from exc
        except (WorkspaceError, OSError) as exc:
            raise ApiContractError(
                "workspace_state_invalid",
                "The active workspace state is invalid or unreadable.",
                status_code=500,
            ) from exc

    @app.post("/v1/workspaces", tags=["workspaces"])
    def create_workspace(payload: dict[str, Any]) -> dict[str, Any]:
        """Create and activate a named local workspace."""
        name = payload.get("name")
        if not isinstance(name, str):
            raise ApiContractError(
                "workspace_name_invalid",
                "Workspace name must be a string.",
                status_code=422,
            )
        try:
            return workspace_store.create(name)
        except WorkspaceConflictError as exc:
            raise ApiContractError(
                "workspace_name_conflict",
                "A workspace with this name already exists.",
                status_code=409,
            ) from exc
        except WorkspaceError as exc:
            raise ApiContractError(
                "workspace_name_invalid",
                str(exc),
                status_code=422,
            ) from exc
        except OSError as exc:
            raise ApiContractError(
                "workspace_create_failed",
                "The workspace could not be created.",
                status_code=500,
            ) from exc

    @app.post("/v1/workspaces/{workspace_id}/open", tags=["workspaces"])
    def open_workspace(workspace_id: str) -> dict[str, Any]:
        """Activate an existing local workspace."""
        try:
            return workspace_store.open(workspace_id)
        except WorkspaceNotFoundError as exc:
            raise ApiContractError(
                "workspace_not_found",
                "The requested workspace does not exist.",
                status_code=404,
            ) from exc
        except WorkspaceConflictError as exc:
            raise ApiContractError(
                "workspace_open_conflict",
                "The workspace cannot be opened in its current state.",
                status_code=409,
            ) from exc
        except WorkspaceError as exc:
            raise ApiContractError(
                "workspace_invalid",
                "The requested workspace is invalid.",
                status_code=422,
            ) from exc
        except OSError as exc:
            raise ApiContractError(
                "workspace_open_failed",
                "The workspace could not be opened.",
                status_code=500,
            ) from exc

    @app.post("/v1/workspaces/operations", tags=["workspaces"])
    def record_workspace_operation(payload: dict[str, Any]) -> dict[str, Any]:
        """Persist a DR24 acquisition lifecycle event in the active workspace."""
        try:
            return workspace_store.record_operation(payload)
        except WorkspaceNotFoundError as exc:
            raise ApiContractError(
                "workspace_not_found",
                "Create or open a workspace before recording an operation.",
                status_code=409,
            ) from exc
        except WorkspaceConflictError as exc:
            raise ApiContractError(
                "workspace_operation_conflict",
                str(exc),
                status_code=409,
            ) from exc
        except WorkspaceError as exc:
            raise ApiContractError(
                "workspace_operation_invalid",
                str(exc),
                status_code=422,
            ) from exc
        except OSError as exc:
            raise ApiContractError(
                "workspace_operation_persist_failed",
                "The workspace operation could not be saved.",
                status_code=500,
            ) from exc

    @app.get(
        "/v1/workspaces/exports/{file_name}",
        response_class=Response,
        tags=["workspaces"],
    )
    def get_workspace_export(
        file_name: str,
        workspace_id: str | None = Query(default=None),
    ) -> Response:
        """Read one verified export from the selected workspace."""
        try:
            export_path = workspace_store.export_path(file_name, workspace_id)
            return Response(
                content=export_path.read_bytes(),
                media_type="application/json",
                headers={"Content-Disposition": f'attachment; filename="{file_name}"'},
            )
        except WorkspaceNotFoundError as exc:
            raise ApiContractError(
                "workspace_export_not_found",
                "The requested workspace export was not found.",
                status_code=404,
            ) from exc
        except WorkspaceError as exc:
            raise ApiContractError(
                "workspace_export_invalid",
                "The requested workspace export is invalid.",
                status_code=422,
            ) from exc
        except OSError as exc:
            raise ApiContractError(
                "workspace_export_read_failed",
                "The workspace export could not be read.",
                status_code=500,
            ) from exc

    @app.post("/v1/workspaces/exports", tags=["workspaces"])
    def save_workspace_export(
        payload: dict[str, Any],
        workspace_id: str | None = Query(default=None),
    ) -> dict[str, Any]:
        """Save a reproducible raw DR24 export inside its owning workspace."""
        try:
            return workspace_store.save_export(payload, workspace_id)
        except WorkspaceNotFoundError as exc:
            raise ApiContractError(
                "workspace_not_found",
                "Create or open a workspace before saving an export.",
                status_code=409,
            ) from exc
        except WorkspaceConflictError as exc:
            raise ApiContractError(
                "workspace_export_conflict",
                str(exc),
                status_code=409,
            ) from exc
        except WorkspaceError as exc:
            raise ApiContractError(
                "workspace_export_invalid",
                str(exc),
                status_code=422,
            ) from exc
        except OSError as exc:
            raise ApiContractError(
                "workspace_export_persist_failed",
                "The workspace export could not be saved.",
                status_code=500,
            ) from exc

    @app.post(
        "/v1/workspaces/{workspace_id}/feature-reports",
        tags=["workspaces"],
    )
    def save_workspace_feature_report(
        workspace_id: str,
        payload: DR24FeatureAnalysisResponse,
    ) -> dict[str, Any]:
        """Persist a provenance-verified DR24 feature analysis in a workspace."""
        try:
            return workspace_store.save_feature_report(
                payload.model_dump(mode="json"),
                workspace_id,
            )
        except WorkspaceNotFoundError as exc:
            raise ApiContractError(
                "workspace_not_found",
                "The requested workspace was not found.",
                status_code=404,
            ) from exc
        except WorkspaceError as exc:
            raise ApiContractError(
                "workspace_feature_report_invalid",
                str(exc),
                status_code=422,
            ) from exc
        except OSError as exc:
            raise ApiContractError(
                "workspace_feature_report_persist_failed",
                "The feature report could not be saved.",
                status_code=500,
            ) from exc

    @app.get(
        "/v1/workspaces/{workspace_id}/feature-reports",
        tags=["workspaces"],
    )
    def list_workspace_feature_reports(workspace_id: str) -> dict[str, Any]:
        """List saved feature reports for one workspace."""
        try:
            return {"items": workspace_store.list_feature_reports(workspace_id)}
        except WorkspaceNotFoundError as exc:
            raise ApiContractError(
                "workspace_not_found",
                "The requested workspace was not found.",
                status_code=404,
            ) from exc
        except WorkspaceError as exc:
            raise ApiContractError(
                "workspace_feature_report_index_invalid",
                str(exc),
                status_code=422,
            ) from exc

    @app.get(
        "/v1/workspaces/{workspace_id}/feature-reports/{file_name}",
        tags=["workspaces"],
    )
    def read_workspace_feature_report(
        workspace_id: str,
        file_name: str,
    ) -> dict[str, Any]:
        """Read a saved, hash-verified DR24 feature report."""
        try:
            report_path = workspace_store.feature_report_path(
                file_name,
                workspace_id,
            )
            report = json.loads(report_path.read_text(encoding="utf-8"))
            if not isinstance(report, dict):
                raise WorkspaceError("Workspace feature report is not a JSON object.")
            return report
        except WorkspaceNotFoundError as exc:
            raise ApiContractError(
                "workspace_feature_report_not_found",
                "The requested workspace feature report was not found.",
                status_code=404,
            ) from exc
        except WorkspaceError as exc:
            raise ApiContractError(
                "workspace_feature_report_invalid",
                str(exc),
                status_code=422,
            ) from exc
        except (OSError, json.JSONDecodeError) as exc:
            raise ApiContractError(
                "workspace_feature_report_read_failed",
                "The workspace feature report could not be read.",
                status_code=500,
            ) from exc

    @app.get(
        "/ready",
        response_model=ServiceStatusResponse,
        tags=["system"],
    )
    def ready() -> ServiceStatusResponse:
        """Return readiness for the configured model registry."""
        version = _resolve_model_version(None, api_settings)
        _ensure_registered_model(version, api_settings)
        return ServiceStatusResponse(
            status="ready",
            model_version=version,
        )

    @app.get(
        "/v1/scientific-validation",
        response_model=ScientificValidationResponse,
        tags=["scientific-validation"],
    )
    def scientific_validation() -> ScientificValidationResponse:
        """Return the current fail-closed scientific release-gate state."""
        result = evaluate_release_gate(
            registry_dir=api_settings.scientific_registry_dir,
            evidence_dir=api_settings.scientific_evidence_dir,
        )
        probe_snapshot = _source_probe_snapshot()
        source_probe = (
            probe_snapshot.get("source_probe")
            if probe_snapshot.get("status") == "SUCCEEDED"
            else None
        )
        return ScientificValidationResponse(
            status=result["status"],
            release_blocking=result["release_blocking"],
            benchmarks=result["benchmarks"],
            blockers=result["blockers"],
            required_checks=result["required_checks"],
            product_gate=result["product_gate"],
            source_probe=source_probe,
            interpretation=result["interpretation"],
        )

    def _source_probe_snapshot() -> dict[str, Any]:
        """Return persisted execution state without exposing local filesystem paths."""
        output_path = api_settings.scientific_evidence_dir / "source_probe.json"
        public_path = "source_probe.json"
        public_location = "configured scientific_evidence_dir"
        with source_probe_state_lock:
            state = dict(source_probe_state)

        status = state.get("status", "NOT_RUN")
        if status in {"QUEUED", "RUNNING", "FAILED", "INTERRUPTED", "INVALID_EVIDENCE"}:
            return {
                **state,
                "output_path": public_path,
                "output_location": public_location,
                "evidence_exists": False,
                "unbound_report_present": output_path.is_file(),
            }

        if not output_path.is_file():
            if status == "SUCCEEDED":
                return {
                    **state,
                    "status": "INVALID_EVIDENCE",
                    "output_path": public_path,
                    "output_location": public_location,
                    "evidence_exists": False,
                    "error_code": "source_probe_report_missing",
                }
            return {
                "status": "NOT_RUN",
                "job_id": state.get("job_id"),
                "output_path": public_path,
                "output_location": public_location,
                "evidence_exists": False,
            }

        try:
            report = json.loads(output_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {
                "status": "INVALID_EVIDENCE",
                "job_id": state.get("job_id"),
                "output_path": public_path,
                "output_location": public_location,
                "evidence_exists": True,
                "error_code": "invalid_source_probe_report",
            }

        if not isinstance(report, dict) or not isinstance(report.get("sources"), list):
            return {
                "status": "INVALID_EVIDENCE",
                "job_id": state.get("job_id"),
                "output_path": public_path,
                "output_location": public_location,
                "evidence_exists": True,
                "error_code": "invalid_source_probe_report",
            }

        sources = [item for item in report["sources"] if isinstance(item, dict)]
        expected_source_ids = {"ztf_dr24_source_subset", "alerce_reference"}
        source_ids = [item.get("source_id") for item in sources]
        allowed_statuses = {"REACHABLE", "UNREACHABLE", "HTTP_ERROR"}
        if (
            len(sources) != len(expected_source_ids)
            or set(source_ids) != expected_source_ids
            or any(item.get("status") not in allowed_statuses for item in sources)
        ):
            return {
                "status": "INVALID_EVIDENCE",
                "job_id": state.get("job_id"),
                "output_path": public_path,
                "output_location": public_location,
                "evidence_exists": True,
                "error_code": "invalid_source_probe_report",
            }

        expected_hash = state.get("report_sha256")
        if status != "SUCCEEDED" or not isinstance(expected_hash, str):
            return {
                "status": "INVALID_EVIDENCE",
                "job_id": state.get("job_id"),
                "output_path": public_path,
                "output_location": public_location,
                "evidence_exists": False,
                "unbound_report_present": True,
                "error_code": "unbound_source_probe_report",
            }
        actual_hash = hashlib.sha256(output_path.read_bytes()).hexdigest()
        if actual_hash != expected_hash:
            return {
                "status": "INVALID_EVIDENCE",
                "job_id": state.get("job_id"),
                "output_path": public_path,
                "output_location": public_location,
                "evidence_exists": False,
                "unbound_report_present": True,
                "error_code": "source_probe_hash_mismatch",
            }

        reachable = sum(item.get("status") == "REACHABLE" for item in sources)
        if reachable == len(sources):
            source_status = "REACHABLE"
        elif reachable == 0:
            source_status = "UNREACHABLE"
        else:
            source_status = "PARTIAL"

        return {
            "status": "SUCCEEDED",
            "job_id": state.get("job_id"),
            "source_status": source_status,
            "source_count": len(sources),
            "reachable_count": reachable,
            "output_path": public_path,
            "output_location": public_location,
            "evidence_exists": True,
            "source_probe": report,
            "interpretation": (
                "Execution success records completion only. Source reachability and "
                "response hashes are provenance evidence, not benchmark validation."
            ),
        }

    def _run_scientific_source_probe(job_id: str) -> None:
        """Execute the fixed probe in a background task and persist every state change."""
        try:
            with source_probe_state_lock:
                if source_probe_state.get("job_id") != job_id:
                    return
                source_probe_state.update(
                    {
                        "status": "RUNNING",
                        "started_at_utc": datetime.now(UTC).isoformat(),
                        "updated_at_utc": datetime.now(UTC).isoformat(),
                    }
                )
                _persist_source_probe_state(source_probe_state)

            output_path = api_settings.scientific_evidence_dir / "source_probe.json"
            from ztf_classifier.validation.source_probe import run as run_source_probe

            report = run_source_probe(output_path)
            if not isinstance(report, dict) or not isinstance(
                report.get("sources"), list
            ):
                raise TypeError("source probe returned an invalid report")
            report_sha256 = hashlib.sha256(output_path.read_bytes()).hexdigest()
            with source_probe_state_lock:
                source_probe_state.update(
                    {
                        "status": "SUCCEEDED",
                        "report_sha256": report_sha256,
                        "completed_at_utc": datetime.now(UTC).isoformat(),
                        "updated_at_utc": datetime.now(UTC).isoformat(),
                    }
                )
                _persist_source_probe_state(source_probe_state)
        except Exception:
            LOGGER.exception("Scientific source probe failed; job_id=%s", job_id)
            with source_probe_state_lock:
                source_probe_state.update(
                    {
                        "status": "FAILED",
                        "error_code": "source_probe_failed",
                        "completed_at_utc": datetime.now(UTC).isoformat(),
                        "updated_at_utc": datetime.now(UTC).isoformat(),
                    }
                )
                _persist_source_probe_state(source_probe_state)
        finally:
            source_probe_run_lock.release()

    @app.get(
        "/v1/scientific-validation/source-probe",
        tags=["scientific-validation"],
    )
    def scientific_source_probe_status() -> dict[str, Any]:
        """Return the latest source-probe execution state and persisted evidence."""
        return _source_probe_snapshot()

    @app.post(
        "/v1/scientific-validation/source-probe",
        status_code=202,
        tags=["scientific-validation"],
    )
    def execute_scientific_source_probe(
        background_tasks: BackgroundTasks,
    ) -> dict[str, Any]:
        """Queue only the fixed, bounded source-provenance probe."""
        if not source_probe_run_lock.acquire(blocking=False):
            raise ApiContractError(
                "scientific_source_probe_running",
                "A source provenance probe is already queued or running.",
                status_code=409,
            )

        job_id = uuid4().hex
        now = datetime.now(UTC).isoformat()
        with source_probe_state_lock:
            source_probe_state.clear()
            source_probe_state.update(
                {
                    "status": "QUEUED",
                    "job_id": job_id,
                    "report_sha256": None,
                    "queued_at_utc": now,
                    "updated_at_utc": now,
                }
            )
            try:
                _persist_source_probe_state(source_probe_state)
            except OSError as exc:
                source_probe_run_lock.release()
                source_probe_state.update(
                    {
                        "status": "FAILED",
                        "error_code": "source_probe_state_persist_failed",
                    }
                )
                raise ApiContractError(
                    "scientific_source_probe_failed",
                    "The source-probe job state could not be persisted.",
                    status_code=500,
                ) from exc

        background_tasks.add_task(_run_scientific_source_probe, job_id)
        return _source_probe_snapshot()

    @app.get(
        "/v1/features/backends",
        response_model=FeatureBackendListResponse,
        tags=["features"],
    )
    def list_feature_backends() -> FeatureBackendListResponse:
        """Return backends available through generic ALeRCE analysis routes."""
        return FeatureBackendListResponse(
            backends=[
                FeatureBackendResponse(**metadata)
                for metadata in selected_feature_engine.all_backend_metadata()
                if metadata["name"] != "dr24_native"
            ]
        )

    @app.get(
        "/v1/model",
        response_model=ModelResponse,
        tags=["models"],
    )
    def model() -> ModelResponse:
        """Return metadata for the configured/default production model."""
        version = _resolve_model_version(None, api_settings)
        _, entry = _ensure_registered_model(version, api_settings)
        return ModelResponse(
            model_version=entry.model_version,
            model_family=entry.model_family,
            artifact_schema_version=entry.artifact_schema_version,
            feature_schema_version=entry.feature_schema_version,
            feature_count=entry.feature_count,
            classes=list(entry.classes),
            dataset_sha256=entry.dataset_sha256,
            feature_schema_sha256=entry.feature_schema_sha256,
        )

    def run_prediction(payload: PredictionRequest) -> PredictionResponse:
        """Run inference through the application service only."""
        model_version = _resolve_model_version(
            payload.model_version,
            api_settings,
        )
        _ensure_registered_model(model_version, api_settings)
        dataset = pd.DataFrame.from_records(payload.records)
        if dataset.empty:
            raise ApiContractError(
                "empty_dataset",
                "records must contain at least one row.",
                status_code=422,
            )
        try:
            result = service.predict_registered_dataframe(
                dataset=dataset,
                registry_dir=_registry(api_settings).root_dir,
                model_version=model_version,
            )
        except ApplicationInferenceError as exc:
            raise ApiContractError(
                "inference_failed",
                "Production prediction failed.",
                status_code=500,
            ) from exc
        return _serialize_prediction(dataset, result)

    @app.post(
        "/v1/objects/{oid}/jobs",
        response_model=AnalysisJobResponse,
        status_code=202,
        tags=["jobs"],
    )
    def submit_analysis_job(
        oid: str,
        request: AnalysisJobRequest,
    ) -> AnalysisJobResponse:
        """Persist an analysis request for asynchronous execution."""
        if request.feature_backend == "dr24_native":
            raise ApiContractError(
                "feature_backend_source_mismatch",
                "Use the DR24 native feature-analysis endpoint; this job route uses the ALeRCE observation source.",
                status_code=422,
            )
        if request.feature_backend not in selected_feature_engine.list_backends():
            raise ApiContractError(
                "feature_backend_not_found",
                f"Feature backend is not registered: {request.feature_backend}",
                status_code=404,
            )
        record = jobs.create(
            oid=oid,
            survey=request.survey,
            model_version=request.model_version,
            feature_backend=request.feature_backend,
            feature_parameters=request.feature_parameters,
        )
        return AnalysisJobResponse(**record.to_dict())

    @app.get(
        "/v1/jobs",
        response_model=AnalysisJobListResponse,
        tags=["jobs"],
    )
    def list_analysis_jobs(
        status: str | None = Query(default=None, min_length=1, max_length=16),
        limit: int = Query(default=100, ge=1, le=1000),
        offset: int = Query(default=0, ge=0),
    ) -> AnalysisJobListResponse:
        """Return a bounded operational view of durable analysis jobs."""
        try:
            records = jobs.list(status=status, limit=limit, offset=offset)
        except ValueError as exc:
            raise ApiContractError(
                "job_query_invalid",
                str(exc),
                status_code=422,
            ) from exc
        return AnalysisJobListResponse(
            items=[AnalysisJobResponse(**record.to_dict()) for record in records],
            limit=limit,
            offset=offset,
        )

    @app.get(
        "/v1/jobs/{job_id}",
        response_model=AnalysisJobResponse,
        tags=["jobs"],
    )
    def get_analysis_job(job_id: str) -> AnalysisJobResponse:
        """Return the durable state of an analysis job."""
        try:
            record = jobs.get(job_id)
        except KeyError as exc:
            raise ApiContractError(
                "job_not_found",
                f"Analysis job was not found: {job_id}",
                status_code=404,
            ) from exc
        return AnalysisJobResponse(**record.to_dict())

    def _scientific_result_response(record: Any) -> ScientificResultResponse:
        """Serialize one durable scientific result without rebuilding its payload."""
        return ScientificResultResponse(**record.to_dict())

    @app.get(
        "/v1/jobs/{job_id}/result",
        response_model=ScientificResultResponse,
        tags=["jobs"],
    )
    def get_job_result(job_id: str) -> ScientificResultResponse:
        """Return the canonical durable scientific result for a completed job."""
        try:
            job = jobs.get(job_id)
        except KeyError as exc:
            raise ApiContractError(
                "job_not_found",
                f"Analysis job was not found: {job_id}",
                status_code=404,
            ) from exc

        if job.status != "succeeded" or job.scientific_result_id is None:
            raise ApiContractError(
                "job_result_not_ready",
                "A durable scientific result is not available for this job.",
                status_code=409,
            )

        try:
            record = results.get(job.scientific_result_id)
        except KeyError as exc:
            raise ApiContractError(
                "job_result_not_found",
                "The durable scientific result could not be found.",
                status_code=404,
            ) from exc
        return _scientific_result_response(record)

    @app.get(
        "/v1/results/{result_id}",
        response_model=ScientificResultResponse,
        tags=["results"],
    )
    def get_scientific_result(result_id: str) -> ScientificResultResponse:
        """Return a durable scientific result by stable result ID."""
        try:
            record = results.get(result_id)
        except KeyError as exc:
            raise ApiContractError(
                "scientific_result_not_found",
                f"Scientific result was not found: {result_id}",
                status_code=404,
            ) from exc
        return _scientific_result_response(record)

    @app.get(
        "/v1/results/{result_id}/report",
        response_class=Response,
        tags=["reports"],
    )
    def get_scientific_result_report(result_id: str) -> Response:
        """Render a durable scientific result without re-running inference."""
        try:
            record = results.get(result_id)
        except KeyError as exc:
            raise ApiContractError(
                "scientific_result_not_found",
                f"Scientific result was not found: {result_id}",
                status_code=404,
            ) from exc
        return Response(
            content=reports.render_markdown(record),
            media_type="text/markdown",
            headers={
                "Content-Disposition": (
                    f'attachment; filename="ztf-analysis-{record.result_id}.md"'
                )
            },
        )

    @app.get(
        "/v1/catalog/results",
        response_model=ScientificCatalogResponse,
        tags=["catalog"],
    )
    def query_scientific_catalog(
        oid: str | None = Query(default=None, min_length=1, max_length=256),
        survey: str | None = Query(default=None, min_length=1, max_length=32),
        model_version: str | None = Query(default=None, min_length=1, max_length=128),
        created_after: str | None = Query(default=None, min_length=1, max_length=64),
        created_before: str | None = Query(default=None, min_length=1, max_length=64),
        limit: int = Query(default=100, ge=1, le=1000),
        offset: int = Query(default=0, ge=0),
    ) -> ScientificCatalogResponse:
        """Query persisted scientific results without executing inference."""
        try:
            page = catalog.query(
                oid=oid,
                survey=survey,
                model_version=model_version,
                created_after=created_after,
                created_before=created_before,
                limit=limit,
                offset=offset,
            )
        except ValueError as exc:
            raise ApiContractError(
                "catalog_query_invalid",
                str(exc),
                status_code=422,
            ) from exc
        return ScientificCatalogResponse(
            items=[_scientific_result_response(item) for item in page.items],
            total=page.total,
            limit=page.limit,
            offset=page.offset,
            has_next=page.has_next,
        )

    @app.get(
        "/v1/catalog/results.csv",
        response_class=Response,
        tags=["catalog"],
    )
    def export_scientific_catalog(
        oid: str | None = Query(default=None, min_length=1, max_length=256),
        survey: str | None = Query(default=None, min_length=1, max_length=32),
        model_version: str | None = Query(default=None, min_length=1, max_length=128),
        created_after: str | None = Query(default=None, min_length=1, max_length=64),
        created_before: str | None = Query(default=None, min_length=1, max_length=64),
        limit: int = Query(default=1000, ge=1, le=1000),
        offset: int = Query(default=0, ge=0),
    ) -> Response:
        """Export one bounded deterministic catalog page as CSV."""
        try:
            page = catalog.query(
                oid=oid,
                survey=survey,
                model_version=model_version,
                created_after=created_after,
                created_before=created_before,
                limit=limit,
                offset=offset,
            )
        except ValueError as exc:
            raise ApiContractError(
                "catalog_query_invalid",
                str(exc),
                status_code=422,
            ) from exc
        return Response(
            content=catalog.export_csv(page),
            media_type="text/csv",
            headers={
                "Content-Disposition": 'attachment; filename="scientific-catalog.csv"'
            },
        )

    @app.get(
        "/v1/objects/{oid}/results/latest",
        response_model=ScientificResultResponse,
        tags=["results"],
    )
    def get_latest_object_result(
        oid: str,
        survey: str = "ztf",
    ) -> ScientificResultResponse:
        """Return the newest durable scientific result for one object."""
        record = results.latest_for_object(oid, survey=survey)
        if record is None:
            raise ApiContractError(
                "scientific_result_not_found",
                f"No durable scientific result was found for object: {oid}",
                status_code=404,
            )
        return _scientific_result_response(record)

    @app.post(
        "/v1/objects/{oid}/analysis",
        response_model=ObjectAnalysisResponse,
        tags=["analysis"],
    )
    def object_analysis(
        oid: str,
        request: ObjectAnalysisRequest,
    ) -> ObjectAnalysisResponse:
        """Run source-backed observations through the shared scientific executor."""
        if request.feature_backend == "dr24_native":
            raise ApiContractError(
                "feature_backend_source_mismatch",
                "Use /v1/dr24/objects/{objectid}/features; generic object analysis uses the ALeRCE observation source.",
                status_code=422,
            )
        if request.feature_backend not in selected_feature_engine.list_backends():
            raise ApiContractError(
                "feature_backend_not_found",
                f"Feature backend is not registered: {request.feature_backend}",
                status_code=404,
            )
        try:
            result = executor.execute(
                oid=oid,
                survey=request.survey,
                model_version=request.model_version,
                feature_backend=request.feature_backend,
                feature_parameters=request.feature_parameters,
            )
        except ApiContractError:
            raise
        except ValueError as exc:
            raise ApiContractError(
                "analysis_validation_failed",
                str(exc),
                status_code=422,
            ) from exc
        except Exception as exc:
            raise ApiContractError(
                "analysis_failed",
                "Object analysis could not be completed.",
                status_code=502,
            ) from exc

        prediction_data = result["prediction"]
        prediction = PredictionItem(**prediction_data)
        return ObjectAnalysisResponse(
            oid=result["oid"],
            survey=result["survey"],
            observation_count=result["observation_count"],
            observations=result["observations"],
            features=result["features"],
            feature_schema_version=result["feature_schema_version"],
            feature_backend=result["feature_backend"],
            feature_parameters=result["feature_parameters"],
            feature_provenance=result["feature_provenance"],
            prediction=prediction,
            model_version=result["model_version"],
            model_family=result["model_family"],
            diagnostics=result["diagnostics"],
            model_provenance=result["model_provenance"],
            observation_provenance=result["observation_provenance"],
            warnings=result["warnings"],
        )

    @app.post(
        "/v1/dr24/lightcurves",
        tags=["observations"],
    )
    def dr24_native_lightcurves(
        payload: DR24LightcurveBatchRequest,
        request: Request,
    ) -> dict[str, Any]:
        """Return up to ten source-native DR24 OIDs without cross-OID grouping."""
        try:
            return observations.get_dr24_native_lightcurves(payload.objectids)
        except ValueError as exc:
            raise ApiContractError(
                "dr24_request_invalid",
                str(exc),
                status_code=422,
            ) from exc
        except Exception as exc:
            request_id = getattr(request.state, "request_id", None)
            LOGGER.exception(
                "DR24 batch acquisition failed; request_id=%s; requested_oids=%s",
                request_id,
                payload.objectids,
            )
            raise ApiContractError(
                "dr24_acquisition_failed",
                "DR24 light-curve acquisition failed. No alternate source was used.",
                status_code=502,
            ) from exc

    @app.get(
        "/v1/dr24/objects/{objectid}/lightcurve",
        tags=["observations"],
    )
    def dr24_native_lightcurve(objectid: int, request: Request) -> dict[str, Any]:
        """Return source-native DR24 epochs and acquisition provenance."""
        if objectid <= 0:
            raise ApiContractError(
                "dr24_objectid_invalid",
                "DR24 objectid must be a positive integer.",
                status_code=422,
            )
        try:
            return observations.get_dr24_native_lightcurve(objectid)
        except Exception as exc:
            request_id = getattr(request.state, "request_id", None)
            LOGGER.exception(
                "DR24 single-object acquisition failed; request_id=%s; objectid=%s",
                request_id,
                objectid,
            )
            raise ApiContractError(
                "dr24_acquisition_failed",
                "DR24 light-curve acquisition failed. No alternate source was used.",
                status_code=502,
            ) from exc

    @app.post(
        "/v1/dr24/objects/{objectid}/features",
        response_model=DR24FeatureAnalysisResponse,
        tags=["analysis"],
    )
    def dr24_native_feature_analysis(
        objectid: int,
        request: Request,
        quality_policy: str = Query(
            default="strict_clean",
            pattern="^(strict_clean|likely_usable)$",
        ),
    ) -> DR24FeatureAnalysisResponse:
        """Compute experimental features without converting DR24 source values."""
        if objectid <= 0:
            raise ApiContractError(
                "dr24_objectid_invalid",
                "DR24 objectid must be a positive integer.",
                status_code=422,
            )
        try:
            payload = observations.get_dr24_native_lightcurve(objectid)
            records = payload.get("records", [])
            record = next(
                (
                    item
                    for item in records
                    if isinstance(item, dict) and item.get("objectid") == objectid
                ),
                None,
            )
            if record is None:
                raise ApiContractError(
                    "dr24_object_not_found",
                    f"No DR24 light curve was returned for objectid: {objectid}",
                    status_code=404,
                    details=[
                        {
                            "missing_oids": payload.get("provenance", {}).get(
                                "missing_oids", []
                            )
                        }
                    ],
                )
            epochs = record.get("epochs", [])
            if not epochs:
                raise ApiContractError(
                    "dr24_feature_input_empty",
                    "The DR24 object has no source epochs for feature extraction.",
                    status_code=422,
                )
            frame = pd.DataFrame.from_records(epochs)
            frame["objectid"] = int(record["objectid"])
            frame["filterid"] = int(record["filterid"])
            frame["fieldid"] = int(record["fieldid"])
            frame["rcid"] = int(record["rcid"])
            parameters = build_dr24_feature_parameters(quality_policy)
            feature_result = selected_feature_engine.compute(
                frame,
                backend="dr24_native",
                parameters=parameters,
            )
            backend = selected_feature_engine.get_backend("dr24_native")
            diagnostics = backend.diagnose(frame, parameters=parameters)
        except ApiContractError:
            raise
        except ValueError as exc:
            raise ApiContractError(
                "dr24_feature_analysis_invalid",
                str(exc),
                status_code=422,
            ) from exc
        except Exception as exc:
            request_id = getattr(request.state, "request_id", None)
            LOGGER.exception(
                "DR24 native feature analysis failed; request_id=%s; objectid=%s",
                request_id,
                objectid,
            )
            raise ApiContractError(
                "dr24_feature_analysis_failed",
                "DR24 native feature analysis failed. No alternate source or model was used.",
                status_code=502,
            ) from exc

        features = {
            name: None if pd.isna(value) else float(value)
            for name, value in feature_result.values.items()
        }
        feature_provenance = feature_result.provenance.to_dict()
        feature_output_manifest = {
            "feature_schema_version": feature_provenance["feature_schema_version"],
            "input_observation_sha256": feature_provenance["input_observation_sha256"],
            "feature_order_sha256": diagnostics["feature_order_sha256"],
            "parameters": feature_provenance["parameters"],
            "features": features,
        }
        feature_provenance["feature_output_sha256"] = hashlib.sha256(
            json.dumps(
                feature_output_manifest,
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
                allow_nan=False,
            ).encode("utf-8")
        ).hexdigest()
        selected_count = sum(
            int(item["selected_epoch_count"]) for item in diagnostics["bands"].values()
        )
        warnings: list[str] = []
        if not any(
            item["basic_features_eligible"] for item in diagnostics["bands"].values()
        ):
            warnings.append(
                "No g/r band met the minimum observation count for basic features."
            )
        if not any(
            item["periodicity_features_eligible"]
            for item in diagnostics["bands"].values()
        ):
            warnings.append(
                "No g/r band met the minimum observation count for periodicity features."
            )

        provenance = payload.get("provenance", {})
        return DR24FeatureAnalysisResponse(
            schema_version="ztf-dr24-feature-analysis-response-v2",
            source=str(provenance.get("source", "IRSA ZTF DR24 Lightcurves HATS")),
            release=str(provenance.get("release", "DR24")),
            objectid=int(record["objectid"]),
            filterid=int(record["filterid"]),
            fieldid=int(record["fieldid"]),
            rcid=int(record["rcid"]),
            raw_epoch_count=len(epochs),
            selected_epoch_count=selected_count,
            feature_schema_version=feature_result.feature_schema_version,
            features=features,
            feature_provenance=feature_provenance,
            diagnostics=diagnostics,
            observation_provenance=provenance,
            runtime_provenance=_dr24_runtime_provenance(),
            classification_status="NOT_EVALUATED",
            warnings=warnings,
        )

    @app.get(
        "/v1/objects/{oid}",
        response_model=ObjectObservationResponse,
        tags=["observations"],
    )
    def object_summary(oid: str, survey: str = "ztf") -> ObjectObservationResponse:
        """Return an object summary derived from normalized observations."""
        try:
            summary = observations.get_object_summary(oid, survey=survey)
        except ValueError as exc:
            raise ApiContractError(
                "object_not_found",
                f"No valid observations available for object: {oid}",
                status_code=404,
            ) from exc
        except Exception as exc:
            raise ApiContractError(
                "observation_acquisition_failed",
                "Object observations could not be acquired.",
                status_code=502,
            ) from exc
        payload = summary.to_dict()
        provenance = payload.pop("provenance")
        return ObjectObservationResponse(object=payload, provenance=provenance)

    @app.get(
        "/v1/objects/{oid}/observations",
        response_model=ObservationResponse,
        tags=["observations"],
    )
    def object_observations(
        oid: str,
        survey: str = "ztf",
    ) -> ObservationResponse:
        """Return normalized photometric observations for one object."""
        try:
            records, provenance = observations.get_observations(
                oid,
                survey=survey,
            )
        except ValueError as exc:
            raise ApiContractError(
                "observation_validation_failed",
                "Object observations failed validation.",
                status_code=422,
            ) from exc
        except Exception as exc:
            raise ApiContractError(
                "observation_acquisition_failed",
                "Object observations could not be acquired.",
                status_code=502,
            ) from exc
        return ObservationResponse(
            oid=oid,
            observations=[record.to_dict() for record in records],
            observation_count=len(records),
            provenance=provenance.to_dict(),
        )

    @app.post(
        "/v1/predict",
        response_model=PredictionResponse,
        tags=["inference"],
    )
    def predict(payload: PredictionRequest) -> PredictionResponse:
        """Classify one or more feature rows."""
        return run_prediction(payload)

    @app.post(
        "/v1/batch",
        response_model=PredictionResponse,
        tags=["inference"],
    )
    def batch(payload: PredictionRequest) -> PredictionResponse:
        """Batch endpoint using the same stable inference contract."""
        return run_prediction(payload)

    return app


app = create_app()


__all__ = ["API_VERSION", "app", "create_app"]
