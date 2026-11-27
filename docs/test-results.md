# Test Results

Demonstration executed on Ubuntu 24.04.3 LTS (WSL 2). All 9 acceptance tests verified and recorded.

## Environment Summary

| Property | Value |
|---|---|
| OS | Ubuntu 24.04.3 LTS (noble) under WSL 2 |
| Kernel | Linux Garv 6.6.87.2-microsoft-standard-WSL2 (x86_64) |
| Hostname | `Garv` (simulated lab server: `lab-server` in Nagios) |
| Web Service | Nginx 1.24 on port 8000 |
| Nagios UI Host | Apache 2.4 on port 8080 |
| Puppet | 8.4.0 (agentless local apply) |
| Nagios Core | 4.4.6 with Digest authentication (`nagiosadmin`) |
| Plugins | `monitoring-plugins-basic` 2.3.5 (`check_http`, `check_disk`, `check-host-alive`) |

---

## Test Results Matrix

| ID | Test Case | Procedure | Expected Result | Actual Result | Status | Evidence |
|---|---|---|---|---|---|---|
| **T-01** | Host identity & service control | Check OS, kernel, hostname, and service control | Simulated server identified; services controllable | Ubuntu 24.04.3 LTS, hostname `Garv`, services controllable | **PASS** | [command-log.md](command-log.md#t-01) |
| **T-02** | First Puppet apply | `puppet parser validate` followed by `puppet apply` | Syntax valid; package, files, and service configured | Applied in 0.61s; test page served on port 8000 | **PASS** | [command-log.md](command-log.md#t-02), [07-test-web-page.png](screenshots/07-test-web-page.png) |
| **T-03** | Second Puppet apply (idempotence) | Run identical `puppet apply` command a second time | No changes needed; 0 resources altered | Catalog compiled; 0 resources changed | **PASS** | [command-log.md](command-log.md#t-03) |
| **T-04** | Drift correction | Modify `/var/www/html/index.html`, verify drift, re-apply Puppet | Declared content restored; Nginx refreshed | Original HTML restored; returns HTTP 200 | **PASS** | [command-log.md](command-log.md#t-04) |
| **T-05** | Validate Nagios config & verify dashboard | `nagios4 -v /etc/nagios4/nagios.cfg`; open `http://localhost:8080/nagios4/` | 0 warnings, 0 errors; web UI reachable and authenticated | Total Warnings: 0, Total Errors: 0; dashboard shows OK | **PASS** | [01-healthy-baseline.png](screenshots/01-healthy-baseline.png) |
| **T-06** | Service outage observation | `systemctl stop nginx`; observe Nagios retries | Transitions through SOFT states to HARD CRITICAL (3 attempts) | Detected at 20:36:08 (SOFT 1), 20:37:02 (SOFT 2), 20:37:58 (HARD 3 CRITICAL) | **PASS** | [02-alert-history-transitions.png](screenshots/02-alert-history-transitions.png), [03-nagios-event-log.png](screenshots/03-nagios-event-log.png) |
| **T-07** | Recovery via runbook | Run `systemctl start nginx`; verify page; wait for Nagios cycle | Service active; test page returns 200; Nagios returns to OK | Nginx started; Nagios registered HARD OK recovery | **PASS** | [04-recovered-state.png](screenshots/04-recovered-state.png), [runbook.md](runbook.md) |
| **T-08** | Disk-space check | Inspect `Lab Server Disk Space` in Nagios dashboard | Real root filesystem usage checked against 20%/10% thresholds | Status OK; free space checked against thresholds | **PASS** | [05-disk-space-detail.png](screenshots/05-disk-space-detail.png) |
| **T-09** | Repository reproducibility | Review repo structure, README instructions, and verify fresh execution path | Repository self-contained; evaluator can reproduce without external dependencies | All configs, manifests, runbooks, logs, and screenshots organized | **PASS** | [README.md](../README.md) |

---

## Service Checks Details

### 1. Web Service HTTP Check (`Lab Web Service HTTP`)
- **Plugin command:** `/usr/lib/nagios/plugins/check_http -H 127.0.0.1 -I 127.0.0.1 -p 8000`
- **Normal state:** `HTTP OK: HTTP/1.1 200 OK`
- **Outage state:** `connect to address 127.0.0.1 and port 8000: Connection refused (HTTP CRITICAL - Unable to open TCP socket)`
- **Observed soft-to-hard timing:**
  - Nginx stopped
  - Attempt 1/3 (SOFT CRITICAL)
  - Attempt 2/3 (SOFT CRITICAL, ~60s retry)
  - Attempt 3/3 (HARD CRITICAL, confirmed failure)
  - Nginx restarted via runbook
  - Attempt 1/3 (HARD OK RECOVERY)

### 2. Disk Space Check (`Lab Server Disk Space`)
- **Plugin command:** `/usr/lib/nagios/plugins/check_disk -w 20% -c 10% -p /`
- **Observed output:** `DISK OK - free space: / 975759 MiB (99% inode=99%)`
- **Behavior during outage:** Remained OK throughout web service stoppage.
