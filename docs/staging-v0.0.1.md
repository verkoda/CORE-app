# CORE v0.0.1 staging acceptance

Use the existing SSH alias core and verified host identity. Clone or update the repo to the exact approved commit in a new isolated checkout. Run the tests on Linux and capture the summary, not credentials. Use a non-root account, unique private random password, and an unused loopback port (default 8787). Do not install permanent system units or modify existing apps. Stop the staging process when testing concludes, or leave it running in an explicitly identified temporary user session if requested.

Verify:
- Health returns 200 with version 0.0.1; host and UI return 401 without credentials, 200 with correct credentials, and write requests return 405.
- Listener is loopback only; no LAN/public exposure, no Tailscale changes.
- Compare CPU, RAM, root storage, temperature, uptime, power and network to local Linux tools; label unsupported sensors unavailable. CPU varies with sample interval.
- Dashboard works at phone and desktop widths, refresh button works, paused/background tab does not repeatedly poll, interruption visibly marks previous sample stale.
- Capture runtime CPU/RSS during idle and polling. Verify no FORGE service, production data or device credentials changed.
- Record exact checked-out commit and test results; provide owner with SSH tunnel URL and instructions to enter the password privately.

Not production-qualified. No persistent storage is required for this read-only release; do not create a database before the registry needs one. No remote administration actions, service registry, incident counts, push notifications or PWA install support are claimed. Private mobile HTTPS access requires separately reviewed authentication/routing; do not weaken the loopback boundary. Reinstall on Debian later from GitHub, using fresh private credentials. Preserve original disk.
