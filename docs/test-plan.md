# Test Plan

Run these checks during the demonstration and record the results in test-results.md.

## Test Cases

| ID | Test | Procedure | Expected Result | Evidence to Capture |
|---|---|---|---|---|
| T-01 | Host identity & service control | Launch WSL Ubuntu; inspect hostname and OS; verify service controls | Environment available; hostname identified; services controllable | Terminal output showing OS version and systemctl status |
| T-02 | First Puppet apply | `puppet parser validate ...` then `sudo puppet apply --modulepath puppet/modules -e 'include lab_service'` | Package, files, and Nginx service reach declared state on port 8000 | Puppet apply output and `curl http://localhost:8000/` |
| T-03 | Second Puppet apply (idempotence) | Run identical apply command | No changes required; 0 resources changed | Second Puppet apply output |
| T-04 | Configuration drift correction | Modify `/var/www/html/index.html`; verify drift; re-run Puppet | Declared content restored; original HTML returned | Diff/curl output before and after Puppet apply |
| T-05 | Validate Nagios configuration | Run `sudo nagios4 -v /etc/nagios4/nagios.cfg`; load `http://localhost:8080/nagios4/` | 0 warnings, 0 errors; web UI reachable and authenticated | Nagios pre-flight output and dashboard view |
| T-06 | Service failure simulation | Run `sudo systemctl stop nginx`; observe Nagios retries | Transitions from OK → Soft CRITICAL (1/3, 2/3) → Hard CRITICAL (3/3) | Alert history and event log entries |
| T-07 | Service recovery via runbook | Run `sudo systemctl start nginx`; verify page response | Page returns HTTP 200; Nagios transitions back to Hard OK | Status output and recovered dashboard view |
| T-08 | Disk space check | Inspect `Lab Server Disk Space` in Nagios dashboard | Real root filesystem usage checked against 20%/10% thresholds | Service detail view showing free MB and percentage |
| T-09 | Repository reproducibility | Clone and run workflow commands from scratch | Setup and execution succeed on a clean Ubuntu environment | Command logs and documentation checklist |
