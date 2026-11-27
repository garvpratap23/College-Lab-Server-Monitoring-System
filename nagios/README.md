# Nagios Configuration — Check Reference

This directory contains the Nagios object definitions for the College Lab Server Health Monitoring demonstration.

## Nagios Status Vocabulary

| State | Meaning |
|---|---|
| **OK** | The check ran successfully and returned a healthy result. The service or resource is functioning as expected. |
| **WARNING** | The check ran but the result crossed a warning threshold. The service may still work but needs attention. |
| **CRITICAL** | The check ran and the result indicates a failure or a critical threshold breach. Immediate investigation is needed. |
| **UNKNOWN** | The check could not determine the state. This usually means the check plugin encountered an error, a timeout, or a misconfiguration. |

### Soft vs. Hard States

Nagios uses soft and hard states to avoid false alarms from temporary glitches:

- **Soft state:** Nagios detected an issue but has not yet reached `max_check_attempts`. The check will retry at the `retry_interval`.
- **Hard state:** The issue persisted through all retry attempts. This is a confirmed state transition.

With `max_check_attempts = 3` and `retry_interval = 1`:
1. First failure: Soft CRITICAL (attempt 1/3)
2. One minute later: Soft CRITICAL (attempt 2/3)
3. One minute later: Hard CRITICAL (attempt 3/3)

Recovery to Hard OK occurs immediately upon the next successful check.

---

## Configured Checks

### Host: `lab-server`

| Property | Value |
|---|---|
| host_name | `lab-server` |
| alias | Simulated College Lab Server |
| address | `127.0.0.1` |
| check_command | `check-host-alive` |
| check_interval | 1 minute |
| retry_interval | 1 minute |
| max_check_attempts | 3 |
| notifications_enabled | 0 |

### Service: Lab Web Service HTTP

| Property | Value |
|---|---|
| service_description | Lab Web Service HTTP |
| check_command | `check_http!-p 8000` |
| What it measures | Connects to `http://127.0.0.1:8000/` and verifies the web server returns HTTP 200 |
| Endpoint | `http://localhost:8000/` (Puppet-managed test page) |
| check_interval | 1 minute |
| retry_interval | 1 minute |
| max_check_attempts | 3 |
| Expected OK output | `HTTP OK: HTTP/1.1 200 OK` |
| Expected CRITICAL output | `Connection refused` or `HTTP CRITICAL` when Nginx is stopped |

### Service: Lab Server Disk Space

| Property | Value |
|---|---|
| service_description | Lab Server Disk Space |
| check_command | `check_local_disk!20%!10%!/` |
| What it measures | Percentage of free disk space on root filesystem (`/`) |
| Warning threshold | Less than 20% free space remaining |
| Critical threshold | Less than 10% free space remaining |
| check_interval | 5 minutes |
| retry_interval | 1 minute |
| max_check_attempts | 3 |
| Expected OK output | `DISK OK - free space: / XXXX MB (XX% inode=XX%)` |

---

## Plugin Locations

| Plugin | Path | Package |
|---|---|---|
| `check_http` | `/usr/lib/nagios/plugins/check_http` | `monitoring-plugins-basic` |
| `check_disk` | `/usr/lib/nagios/plugins/check_disk` | `monitoring-plugins-basic` |
| `check_ping` | `/usr/lib/nagios/plugins/check_ping` | `monitoring-plugins-basic` |

---

## Validation and Reload

Validate configuration:
```bash
sudo nagios4 -v /etc/nagios4/nagios.cfg
```

Restart Nagios:
```bash
sudo systemctl restart nagios4
```
