# CORE — Founding architecture and FORGE extraction register

Status: proposed / repository audit completed; runtime validation and hardware selection pending.
Scope: personal infrastructure only. EXPO remains isolated. RESERVE retains its existing financial ledger and source of truth.

## Source audit

- CORE-app main initially contained only README.md.
- homestead main is the legacy static fallback, not the production source.
- homestead pi-production declares version 0.7.14 at audit time. See [production tree](https://github.com/verkoda/homestead/tree/pi-production).
- Audited repository source and documentation, not the running host. No tests, deploys, credentials, live databases or host configuration were accessed or changed.

## Ownership register

| Existing component | Proposed destination | Migration boundary |
| --- | --- | --- |
| server/shopbrain.py: HTTP server, static dispatch, authentication, pairing | CORE shared HTTP/auth infrastructure | Extract reusable primitives; retain FORGE-specific workspace API and static app release. Preserve legacy API behavior during transition. |
| SQLite initialization, backup, revision mechanics | CORE storage/backup framework | Separate app databases; FORGE owns its workspace schema and data. Preserve workspace, revisions and capture_receipts together. No cross-app direct DB access. |
| Workspace validation, snapshots, revision conflicts, purchases/projects | FORGE domain service | Keep validation, data ownership, optimistic concurrency and idempotency with FORGE. |
| system_status and /api/system | CORE observability | Generic host metrics, service health, platform-specific probes; FORGE revision belongs to its own service. Preserve legacy response via adapter. |
| server/bambu.py and /api/printer | CORE optional device integration | Read-only telemetry with pinned TLS, stale handling and no control commands; FORGE owns presentation. |
| server/codex_usage.py, forge-usage.py, publish_usage.py and usage timer | CORE optional usage integration | Shared sanitized usage cache and scoped access; separately authorize host account, keep Mac fallback until verified. |
| server/forge_link.py, FORGE-LINK.md | CORE optional Google Sheets transport/job framework | FORGE retains purchase command schema, validation, scoped capture endpoints and receipt transaction. Preserve UUID and receipt semantics; one active consumer. |
| Calendar browser bridge and calendar pairing | Later CORE Google integration candidate | Currently client-side; preserve behavior and privacy. Reauthorize explicitly, do not expand scopes or migrate secrets automatically. |
| Weather client | Leave in FORGE initially | Move to optional shared integration only if another app needs it. |
| server/deploy.py, deploy service/timer | CORE release management patterns | Separate application deployment tracks, staged tests, health checks, rollback; no shared privileged updater until reviewed. |
| Backup service/timer and systemd service patterns | CORE operations | Consistent backups, per-service identities, off-device encrypted copies and tested restore. |
| FORGE Mini renderer and firmware | FORGE peripheral | Retain independent service and firmware lifecycle. Maintain workspace/printer/system contracts until bridge is migrated and tested. Renderer/firmware not fully present in audited tree. |
| FORGE UI, PWA assets, TV/desktop/mobile, quests, missions, tasks, loose ends, rabbit holes, supply, shopping workflows | FORGE | No redesign or migration of domain logic to generic CORE. |

## Proposed platform direction (not an approved stack)

Start with a small Linux-hosted Python service framework and SQLite per application, matching existing patterns. No need for PostgreSQL, containers or an orchestration platform initially unless tests or future requirements justify them. Use private HTTPS access, service-specific credentials and least privilege; no public ingress. Application clients should not see infrastructure credentials. Existing read/write/capture credentials are compatibility only, not a cross-application trust model. New pairing should issue revocable app/device-scoped access and avoid exposing broad write credentials. Use versioned contracts for new endpoints (e.g. /api/v1/health), documented response schemas, explicit timeouts and stale/unavailable status. Keep /api/health, /api/workspace, /api/printer, /api/system, /api/pair/* and capture compatibility until dependent clients are migrated.

Suggested layout: core/ (service framework), integrations/ (optional adapters), ops/ (backup/deployment/health), tests/, docs/. App-specific service code stays with its owning application. Use synthetic fixtures and no live secrets. Public repository must not contain personal data, live configuration, device identifiers, credentials, private network details or backups.

## Migration gates

1. Establish independent CORE test service with no production changes; run synthetic auth, API and persistence tests.
2. Assess physical hardware, storage, memory, thermals, power, network, uptime and recovery. Select host only after measurements.
3. Inventory actual installed services, timers, dependencies and client origins on existing host; verify backups including off-host restore. Pin source revisions and reconcile repo with deployed state.
4. Shadow generic host metrics and read-only integrations; compare freshness, results and resource use. Use independent scoped credentials; do not run competing collectors where unsafe.
5. Stage FORGE compatibility adapter against restored copy. Run upstream tests and new contract tests for workspace revision conflicts, capture UUID replay, role denial, pairing, printer stale/reconnect, usage reset/staleness, and TV/mobile/desktop/Mini behavior.
6. Owner-approved cutover: quiesce writers and mailbox consumer, take final consistent backup, verify integrity and revision/receipt counts, switch routing, start exactly one authoritative writer/consumer. Verify pending submissions, sync and existing client access. Keep old host/release intact.
7. Rollback: stop new writes and consumers; reconcile any post-cutover writes before restoring old authority. Never blindly restore a stale backup over newer data. Roll back routing only after authoritative state is verified. Maintain old release and recovery credentials privately.
8. Remove old FORGE infrastructure only after acceptance and a defined stability period, never as part of initial staging. Add RESERVE integration only by separate approved scope.

## Open decisions

Hardware; backend package/framework; authentication implementation; deployment topology; integration ownership approvals; backup retention and off-device destination; versioning/release convention; stability window. Do not deploy or alter FORGE production until owner approval. No current runtime health, test execution, or migration completion is claimed.
