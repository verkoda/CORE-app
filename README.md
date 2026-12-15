# CORE — Infrastructure Control

Version 0.0.1 · private staging · Glacier

CORE is shared personal infrastructure, not the owner of application-specific integrations. See [ADR-001](docs/architecture-and-forge-extraction.md) and [hardware assessment](docs/hardware-assessment.md).

## First release

Read-only Linux telemetry, responsive dashboard, versioned health and host API. CPU utilization is calculated from /proc/stat over a short sampling interval; RAM uses MemAvailable; storage measures the root filesystem; temperature is the maximum available supported CPU sensor. Unsupported measurements are null. Samples are cached for 3 seconds and polled every 5 seconds by visible browser tabs. No service discovery, incidents, backup automation, production authentication, app migration or installed PWA in this release.

Requires Linux and Python 3.10+ standard library only.

## Staging

Run tests: `python3 -m unittest discover -s tests -v`.

On the staging machine, set a unique randomly generated ASCII alphanumeric password of at least 24 characters privately in CORE_PASSWORD, using an interactive secret prompt or a mode-0600 file outside the repo. Do not commit, print, or place it on the command line. Start `python3 -m core.server --port 8787` as an unprivileged user from the checkout. Bind is fixed to 127.0.0.1.

From the authorized Mac: `ssh -N -L 127.0.0.1:8787:127.0.0.1:8787 core` (choose another local port if occupied). Open http://127.0.0.1:8787/ and authenticate with username core and the staging password. Browser Basic authentication is acceptable only for this loopback/SSH staging setup. Do not expose the HTTP listener to the LAN or internet. GitHub Pages cannot run the Python service and must stay disabled for this application.

GET /api/v1/health returns only service/version/status without credentials. GET /api/v1/host and dashboard assets require authentication. All state-changing requests are disabled. No app data, network addresses, private credentials or actual samples belong in this public repository.

Stop the process to roll back. No production FORGE/RESERVE changes or host power/network changes are authorized. See [staging acceptance](docs/staging-v0.0.1.md).

## Roadmap

0.0.2 registry and health checks; 0.0.3 incidents; 0.0.4 backups; 0.0.5 release management. Subject to qualification and approval. CORE only supervises application-owned integrations per ADR-001.
