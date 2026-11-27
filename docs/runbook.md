# Lab Service Runbook

This procedure applies to the Ubuntu demonstration environment under WSL 2. All commands are executed in Ubuntu.

---

## Nagios Status Vocabulary

| State | Meaning | Action Required |
|---|---|---|
| **OK** | The check succeeded and the monitored service is operational. | None. Normal operation. |
| **WARNING** | The metric exceeded the warning threshold but has not reached failure state. | Review resource usage. Service is still functioning. |
| **CRITICAL** | The service is unreachable or the metric exceeded critical threshold. | Immediate investigation and service restart needed. |
| **UNKNOWN** | Check plugin returned an undefined exit code or timed out. | Check command definition and plugin binary. |

Nagios retries failed checks up to `max_check_attempts = 3`. Any failure before attempt 3 is recorded as **SOFT**. When attempt 3 fails, the state transitions to **HARD CRITICAL**. Recovery to **HARD OK** occurs immediately upon the first successful check.

---

## Service Checks Reference

| Check Name | Target | Metric / Threshold | Polling Interval |
|---|---|---|---|
| **Lab Web Service HTTP** | `http://127.0.0.1:8000/` | HTTP status 200 via `check_http -p 8000` | 1 minute check, 1 minute retry |
| **Lab Server Disk Space** | Root filesystem (`/`) | Warning < 20% free, Critical < 10% free | 5 minute check, 1 minute retry |
| **Host: lab-server** | `127.0.0.1` | ICMP / host alive check | 1 minute check, 1 minute retry |

---

## 1. Inspect Service Health

### In Nagios Web Dashboard
1. Open `http://localhost:8080/nagios4/` in your browser.
2. Log in using `nagiosadmin` credentials.
3. Select **Services** in the left menu.
4. Check the status row for `lab-server`. Both `Lab Web Service HTTP` and `Lab Server Disk Space` should display green **OK**.

### In the Terminal
```bash
sudo systemctl status nginx --no-pager
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8000/
df -h /
```

---

## 2. Diagnosing Service Outage

### Web Service CRITICAL
1. Check Nginx process state:
   ```bash
   sudo systemctl status nginx --no-pager
   ```
2. Inspect recent web server error logs:
   ```bash
   sudo journalctl -u nginx -n 30 --no-pager
   ```
3. Verify listening ports:
   ```bash
   sudo ss -tlnp | grep 8000
   ```
4. Verify HTTP response manually:
   ```bash
   curl -I http://127.0.0.1:8000/
   ```

### Disk Space WARNING or CRITICAL
1. Check filesystem usage:
   ```bash
   df -h /
   ```
2. Locate large directories:
   ```bash
   sudo du -sh /var/log/* | sort -rh | head -10
   ```

### Check Plugin UNKNOWN
1. Verify plugin binary exists and is executable:
   ```bash
   ls -la /usr/lib/nagios/plugins/check_http
   ```
2. Validate Nagios configuration syntax:
   ```bash
   sudo nagios4 -v /etc/nagios4/nagios.cfg
   ```

---

## 3. Service Recovery Procedure

### Restart Nginx Web Service
```bash
sudo systemctl start nginx
```

### Verify Service State
```bash
sudo systemctl status nginx --no-pager
```

### Verify Web Response
```bash
curl -s http://localhost:8000/
```

### Confirm Nagios Recovery
Nagios polls every 60 seconds. Observe the Nagios dashboard at `http://localhost:8080/nagios4/` transition back to **OK**.

---

## 4. Configuration Drift Restoration

If web server files or configuration were modified or tampered with, run Puppet to re-enforce the declared state:

```bash
sudo puppet apply --modulepath puppet/modules -e 'include lab_service'
```

---

## 5. Nagios Configuration Changes

When modifying `/etc/nagios4/conf.d/lab-service.cfg`:

1. Validate syntax:
   ```bash
   sudo nagios4 -v /etc/nagios4/nagios.cfg
   ```
2. Restart Nagios service only if validation reports 0 errors:
   ```bash
   sudo systemctl restart nagios4
   ```
