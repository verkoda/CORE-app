# CORE hardware assessment · Phase 0

**December 14, 2026 · Conditional candidate for headless testing. Keep production on the Pi.**

The HP has enough memory to trial a small CORE service alongside a FORGE test instance. Select it as the preferred candidate for that trial only after addressing power reliability and fitting a SATA SSD. Its battery has yet to demonstrate useful reserve, closing the lid can suspend the host, and no sustained combined workload or recovery test has passed yet. Defer a permanent host decision. If power remediation is expensive, compare the all-in cost against a newer low-power machine before buying parts.

## Verified inventory

| Component | Findings |
| --- | --- |
| Computer | HP 15 Notebook PC, board 8175 rev 37.13, BIOS F.36 (June 2017). The product code maps to [HP 15-f233wm](https://support.hp.com/us-en/product/product-specs/hp-15-notebook-pc-series/model/8857447) in the [Kingston catalog](https://www.kingston.com/en/memory/search/model/95866/hp-hpe-15-series-notebook-15-f233wm). That catalog lists an N3050. Live CPU identification takes precedence. |
| CPU | [Intel Celeron N3060](https://www.intel.com/content/www/us/en/products/sku/91832/intel-celeron-processor-n3060-2m-cache-up-to-2-48-ghz/specifications.html), x86-64, two cores and two threads, 1.60 GHz base, up to 2.48 GHz burst, 2 MiB L2. AES, SSE4.2 and NX present. Firmware disables VMX. Native processes need no hardware virtualization. |
| Memory | Single populated slot, Samsung M471B5173DB0-YK0, 4 GiB DDR3L at 1600 MT/s. Intel and the firmware array report 8 GB, but Kingston and the [model-specific service guide discussion](https://h30434.www3.hp.com/t5/Notebook-Hardware-and-Upgrade-Questions/RAM-upgrade/td-p/9067399) specify 4 GB for Celeron models. Treat 4 GB as the supported limit. Skip the RAM purchase. |
| Storage | [Toshiba MQ01ABF050](https://storage.toshiba.com/docs/internal-specialty-documents/chdd-mq01abfxxx-product-overview.pdf), 500 GB (465.8 GiB), 5,400 rpm. SATA negotiated 6 Gb/s. ext4 root had 42 GiB used and 393 GiB available. Use a 2.5-inch, 7 mm SATA SSD in the existing bay. A 500 GB class drive preserves nominal capacity. Retain the HDD intact for recovery. |
| Network | Realtek RTL810xE, 10/100 Mb/s full duplex supported, unplugged. [RTL8188EE](https://fcc.report/FCC-ID/TX2-RTL8188EE/2304743.pdf) 2.4 GHz single-stream 802.11n, up to 150 Mb/s with 40 MHz channels. Observed Wi-Fi link rate 72.2 Mb/s. These are signaling rates. Wired operation and throughput remain untested. |
| System | Linux Mint 22, kernel 6.8.0-90-generic, Cinnamon and LightDM. Running services included NetworkManager, SSH, cron, thermald, UPower, UDisks, CUPS, Avahi and a media server. Several desktop and maintenance services compete for resources. Preserve existing workloads until their disposition is approved. |
| Administration | Verified the SSH host key against the physical console. Two independent logins using the dedicated public key succeeded with password fallback, agent and connection reuse disabled. Password authentication remains available. |

## Measurements

Measured on AC with the existing desktop and applications running. The quiet sample followed log collection. It is a short baseline with no intentional foreground work. A separate sample overlapping diagnostics reached 29% CPU busy and 3.15% I/O wait.

| Test | Result |
| --- | --- |
| Quiet desktop, 60.4 seconds | CPU 7.84% busy, 0.96% I/O wait. Mean available memory 2,057 MiB of 3,821 MiB (about 46% in use). No swap used or swap traffic. |
| Disk over the same interval | 1.88% busy, 250 operations, 0 KiB/s reads and 227 KiB/s writes. About 10% of root filesystem space used. |
| Temperature | Core sensors ranged from 28 to 39 °C at idle. A 30-second two-thread SHA-256 test peaked at 47 °C. Both core throttle counters remained at zero. Sustained thermals require a longer test. |
| Boot | systemd recorded 103.9 seconds overall, including 19.5 seconds in the kernel and 70.3 seconds in userspace. Services can start concurrently. |
| Sequential I/O | 74.2 MiB/s write including final fsync, 107.6 MiB/s read. |
| Random 4 KiB reads | Median 8.16 ms, p95 13.16 ms, maximum 14.74 ms. |
| Random 4 KiB writes with fdatasync per operation | Median 8.91 ms, p95 14.22 ms, maximum 125.60 ms. |

The disk test used one disposable 64 MiB file, one operation at a time and 100 offsets per random test. The OS received cache eviction hints for that file before reads. Caches can still influence results. No raw device writes or changes to existing files were required.

**Desktop diagnosis.** Mechanical seek latency is the leading explanation for slow launches and filesystem-heavy updates. Many small synchronous operations can accumulate noticeable delays. The two-core CPU is a second constraint for active browsing, rendering and updates. A single log scan used about one core. There was ample available RAM and no swapping during sampling. Neither drive failure nor thermal throttling is demonstrated. The specific slowdown was not reproduced under a controlled trace, so this ranking is provisional. An SSD should help storage-bound waits but cannot improve CPU-bound work.

## Reliability findings

- **Drive.** UDisks SMART reported 10,680 powered hours, 28 °C, zero failing or previously failed attributes, and zero bad, reallocated, pending, reported uncorrectable or CRC errors. The command timeout attribute was 3. Track changes and investigate if it rises. The recorded self-test status was successful. No fresh extended surface test was run. A clean snapshot does not guarantee future reliability.
- **Kernel and services.** Across eight retained boots a targeted journal search returned 12 ACPI BIOS errors and 12 ACPI errors. This boot reported a missing firmware symbol during an embedded-controller method. Check power behavior independently. No matching kernel I/O errors, link resets, ext4 errors, machine check events, thermal threshold events or OOM kills surfaced in the search. The failed live-media checksum unit reported a missing checksum file. That alone does not indicate disk corruption.
- **Power.** Charge rose from 0% to 3% on AC, ending at 64 mAh (0.71 Wh). UPower indicated charging but reported a zero instantaneous rate. The controller reports 1,856 mAh (20.6 Wh) both by design and at full charge, with zero cycles reported. These figures do not establish usable battery health or outage runtime. No unplug test or wall-meter measurement was performed. Require an inspected battery, supervised runtime test and verified graceful shutdown or external UPS before relying on power continuity.
- **Sleep.** Cinnamon has idle suspend timeouts of zero on both power sources, lid closure set to suspend and critical battery action set to hibernate. Deep sleep is selected. Two suspend/resume cycles appear this boot. Keep the lid open during evaluation. Test the eventual headless policy and AC restoration separately. No settings were changed.

## Workload fit under [ADR-001](architecture-and-forge-extraction.md)

The [Pi 3 Model B](https://www.raspberrypi.com/products/raspberry-pi-3-model-b/) has four 1.2 GHz ARM cores, 1 GB RAM, 100 Mb/s Ethernet and a microSD slot. This comparison uses board specifications and [FORGE production source](https://github.com/verkoda/homestead/blob/pi-production/server/shopbrain.py), version 0.7.14. This assessment did not run a matched application benchmark. Clock rates alone cannot rank these CPUs.

| Workload | Placement considerations |
| --- | --- |
| CORE health, registry and scheduling | The HP has four times the nominal memory. Use small systemd services and stagger timers so backups and polling do not contend on its two cores. The Pi has more cores but less room alongside the TV browser. |
| FORGE backend and SQLite | FORGE uses WAL, full synchronization and a workspace revision per save. Durable write latency matters more than sequential throughput alone. Favor local SATA SSD storage with a separate FORGE database. Keep the Pi authoritative through validation. |
| Potential RESERVE backend | Budget separately for its workers and database. Preserve its ledger authority and credentials. Only stage after separate approval and a combined load test. |
| Codex usage and future apps | Run one scoped usage collector under CORE after verifying host authorization. Measure peak memory, timer delay and API latency before adding each worker. Keep heavy builds elsewhere. |
| Private access and displays | Both platforms can serve small private requests. Test actual link stability, restart recovery and client trust. After an approved cutover the Pi could retain the TV and local display duties. FORGE retains workshop integrations. |

## Proposed operating model

For a future dedicated host, choose [Debian 13 stable](https://www.debian.org/releases/stable/) amd64 with a minimal headless install, wired networking where practical, security updates and supervised Python services. Use a separate Unix identity, virtual environment, credentials and local SQLite database per application. Keep CORE responsible for shared health, scheduling and recovery orchestration. Keep application logic, integrations and data under their respective owners. Use private HTTPS, scoped access and no public ingress. Keep the existing desktop intact during qualification.

## Preparation checklist

- [ ] Verify off-device encrypted backups and an isolated restore before any disk or OS change. Preserve the original system and a recovery path.
- [ ] Validate final storage, cooling, sustained power, network stability and authorized restart recovery. Test lid and AC-loss behavior under supervision.
- [ ] Measure wall power and run a multi-day soak with synthetic concurrent clients, scheduled jobs, durable writes and backups. Record latency percentiles, swap, temperatures, errors and service recovery.
- [ ] Confirm capacity and approve the host before preparing the OS, private networking or service accounts.
- [ ] Test independent releases, health checks, alerting and rollback. Verify SQLite integrity and restore revisions and capture receipts together.
- [ ] Require separate cutover approval. Maintain one authoritative writer and mailbox consumer. Reconcile intervening writes before rollback and retain the prior host until acceptance.
