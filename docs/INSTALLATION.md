# Installation

## Supported Python environment

- Python: >=3.11.5,<3.12 (see pyproject.toml).
- Linux/WSL is the recommended environment for scientific development workflows.
- Use Python 3.11 for the published v1.0.1 package and source checkout.

## Install the published wheel

Download the v1.0.1 wheel from the official GitHub Releases page:

https://github.com/saeed92m/ztf-classifier/releases

Create and activate a virtual environment:

    python -m venv .venv

Linux/macOS:

    source .venv/bin/activate

Windows PowerShell:

    .\.venv\Scripts\Activate.ps1

Install the downloaded wheel (adjust the path to the saved file):

    python -m pip install --upgrade pip
    python -m pip install .\downloads\ztf_classifier-1.0.1-py3-none-any.whl

Verify the command-line interface:

    ztf-classifier --help

## Source installation

Clone the repository and create the Python 3.11 environment. Install the project in editable mode only when you need to develop or inspect the source.

Use the repository's committed lock file and documented development commands for reproducible contributor workflows. Do not use a different Python minor version unless a separate compatibility test establishes support.

## Windows desktop preview

Windows desktop preview installers are release-specific. Preview 5 remains the latest published desktop pre-release. Preview 6 is still a Draft candidate and is not an official release.

Do not distribute or use a temporary GitHub Actions artifact as a public installer. Wait for an approved GitHub Pre-release and its verified checksum. The Preview 6 candidate must also pass the clean-Windows user workflow and the Park handover gates before it can be presented as accepted.

## Data and scientific artifacts

The software does not require the complete ZTF archive to be stored locally. Use the documented source adapters and bounded retrieval procedures.

The frozen v0.2.0 production model artifact is not currently authenticated in accessible repository evidence. Do not replace it with a lab-smoke artifact. A successful package installation does not prove that the scientific model artifact is available or that scientific validation has passed.

## Next steps

- Read the current Handbook (HANDBOOK_UPDATED_v3.3.md).
- Review the current project status (PROJECT_STATUS_AND_EXECUTION_LEDGER_2026-12-23.md).
- Follow the Park Preview 6 execution roadmap (roadmap/PLATFORM_EXPANSION_ROADMAP.md).
- Review the Model Card and Data Card before interpreting scientific outputs.


## Current Preview 6 status — 2026-12-23

Preview 6 remains unpublished and NO-GO. Preview 5 remains the latest published Windows desktop pre-release. The latest main engineering CI passed, but the Scientific Validation workflow skipped its three source-backed jobs. No current-main clean-Windows acceptance result was verified.

Issues #444 and #445 record open dependency-security blockers. Do not use a draft-branch model artifact or temporary Actions artifact as a production release asset. See the [2026-12-23 readiness audit](acceptance/PREVIEW6_READINESS_AUDIT_2026-12-23.md) before interpreting the current state.
