# CORE — Founding architecture and FORGE extraction register

Status: ownership policy approved by Dakoda Baker on December 14, 2026; repository audit completed; implementation, runtime validation and hardware selection pending.
Scope: personal infrastructure only. EXPO remains isolated. RESERVE retains its existing financial ledger and source of truth.

## Source audit

- CORE-app main initially contained only README.md.
- homestead main is the legacy static fallback, not the production source.
- homestead pi-production declares version 0.7.14 at audit time. See [production tree](https://github.com/verkoda/homestead/tree/pi-production).
- Audited repository source and documentation, not the running host. No tests, deploys, credentials, live databases or host configuration were accessed or changed.

## ADR-001 — Infrastructure ownership and application autonomy

Status: accepted, December 14, 2026. Supersedes the initial proposal to centralize application-specific integrations.

**Decision:** If a service exists exclusively to satisfy the needs of one application, that application owns it. If a service supports the operation of the ecosystem itself, CORE owns it. CORE is the landlord, not the manager of every business occupying the building.

- CORE owns shared infrastructure: authentication primitives and app/device-scoped access, service registry, host and service health, resource monitoring, backup/restore orchestration, deployment/rollback, system logs, scheduling infrastructure, secure credential storage mechanisms, and shared development usage monitoring (Codex). App permissions, credential scope, data schemas, job logic and releases remain isolated. CORE may supervise an app's worker without owning its business logic or having blanket access to its secrets or data.
- FORGE owns Bambu telemetry, its Google Calendar connection, weather, FORGE Link (including Sheets mailbox transport), Stray purchase capture, workspace data and all workshop-specific workflows and displays. CORE may manage execution, health and backups of these services, but does not ingest their domain data by default.
- RESERVE owns its Google Sheets ledger integration, calendar export, financial data and calculations. Existing financial sources of truth and permissions remain unchanged.
- Promote a domain integration to a shared CORE service only after a demonstrated multi-app need, an explicit ownership decision, permission review and compatibility plan. Avoid speculative abstractions and duplicate collectors.
- Applications remain independently deployable; minimize runtime coupling to CORE where practical. Failure of an optional app integration must not impair other applications. EXPO is outside this personal infrastructure.

Rationale: narrower failure domains, less migration risk, simpler credentials and independent application evolution. Tradeoff: applications may initially maintain separate adapters for the same vendor; shared utilities can be extracted when justified.

## Ownership register

| Existing component | Proposed destination | Migration boundary |
| --- | --- | --- |
| server/shopbrain.py: HTTP server, static dispatch, authentication, pairing | CORE shared HTTP/auth primitives | Extract reusable primitives; retain FORGE-specific HTTP routes, workspace API and static app release. Preserve legacy API behavior during transition. |
| SQLite initialization, backup, revision mechanics | CORE storage/backup framework; FORGE revision logic | Separate app databases; FORGE owns its workspace schema, initialization, revision mechanics and data. Preserve workspace, revisions and capture_receipts together. No cross-app direct DB access. |
| Workspace validation, snapshots, revision conflicts, purchases/projects | FORGE domain service | Keep validation, data ownership, optimistic concurrency and idempotency with FORGE. |
| system_status and /api/system | CORE observability | Generic host metrics, service health, platform-specific probes; FORGE revision belongs to its own service. Preserve legacy response via adapter. |
| server/bambu.py and /api/printer | FORGE | Retain collector, credentials, API and presentation. Preserve read-only telemetry, pinned TLS and stale handling. CORE supervises health only. |
| server/codex_usage.py, forge-usage.py, publish_usage.py and usage timer | CORE optional usage integration | Shared sanitized usage cache and scoped access; separately authorize host account, keep Mac fallback until verified. |
| server/forge_link.py, FORGE-LINK.md | FORGE | Retain Sheets transport, purchase command schema, validation, scoped capture endpoints and receipt transaction. CORE may supervise the worker. Preserve UUID and receipt semantics; one active consumer. |
| Calendar browser bridge and calendar pairing | FORGE | Keep app-specific calendar connection and pairing behavior. RESERVE owns its separate calendar export. Reauthorize explicitly if needed; do not expand scopes or migrate secrets automatically. |
| Weather client | FORGE | Retain client; reconsider shared ownership only on demonstrated multi-app need and approval. |
| server/deploy.py, deploy service/timer | CORE release management patterns | Separate application deployment tracks, staged tests, health checks, rollback; no shared privileged updater until reviewed. |
| Backup service/timer and systemd service patterns | CORE operations | Consistent backups, per-service identities, off-device encrypted copies and tested restore. |
| FORGE Mini renderer and firmware | FORGE peripheral | Retain independent service and firmware lifecycle. Maintain workspace/printer/system contracts until bridge is migrated and tested. Renderer/firmware not fully present in audited tree. |
| FORGE UI, PWA assets, TV/desktop/mobile, quests, missions, tasks, loose ends, rabbit holes, supply, shopping workflows | FORGE | No redesign or migration of domain logic to generic CORE. |

## Proposed platform direction (not an approved stack)

Start with a small Linux-hosted Python service framework and SQLite per application, matching existing patterns. No need for PostgreSQL, containers or an orchestration platform initially unless tests or future requirements justify them. Use private HTTPS access, service-specific credentials and least privilege; no public ingress. Application clients should not see infrastructure credentials. Existing read/write/capture credentials are compatibility only, not a cross-application trust model. New pairing should issue revocable app/device-scoped access and avoid exposing broad write credentials. Use versioned contracts for new endpoints (e.g. /api/v1/health), documented response schemas, explicit timeouts and stale/unavailable status. Keep /api/health, /api/workspace, /api/printer, /api/system, /api/pair/* and capture compatibility until dependent clients are migrated.

Suggested layout: core/ (service framework), integrations/ (approved ecosystem-wide adapters only), ops/ (backup/deployment/health), tests/, docs/. App-specific service code stays with its owning application. Use synthetic fixtures and no live secrets. Public repository must not contain personal data, live configuration, device identifiers, credentials, private network details or backups.

## Migration gates

1. Establish independent CORE test service with no production changes; run synthetic auth, API and persistence tests.
2. Assess physical hardware, storage, memory, thermals, power, network, uptime and recovery. Select host only after measurements.
3. Inventory actual installed services, timers, dependencies and client origins on existing host; verify backups including off-host restore. Pin source revisions and reconcile repo with deployed state.
4. Shadow generic host metrics and approved shared Codex usage monitoring; compare freshness, results and resource use. Leave FORGE-specific integration workers with FORGE; verify their health without extracting their logic. Use independent scoped credentials; do not run competing collectors where unsafe.
5. Stage FORGE compatibility adapter against restored copy. Run upstream tests and new contract tests for workspace revision conflicts, capture UUID replay, role denial, pairing, printer stale/reconnect, usage reset/staleness, and TV/mobile/desktop/Mini behavior.
6. Owner-approved cutover: quiesce writers and mailbox consumer, take final consistent backup, verify integrity and revision/receipt counts, switch routing, start exactly one authoritative writer/consumer. Verify pending submissions, sync and existing client access. Keep old host/release intact.
7. Rollback: stop new writes and consumers; reconcile any post-cutover writes before restoring old authority. Never blindly restore a stale backup over newer data. Roll back routing only after authoritative state is verified. Maintain old release and recovery credentials privately.
8. Remove old FORGE infrastructure only after acceptance and a defined stability period, never as part of initial staging. Add RESERVE integration only by separate approved scope.

## Open decisions

Hardware; backend package/framework; authentication implementation; deployment topology; future shared integration promotion approvals; backup retention and off-device destination; versioning/release convention; stability window. Do not deploy or alter FORGE production until owner approval. No current runtime health, test execution, or migration completion is claimed.
