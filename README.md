# College Lab Server Health Monitoring

**Course:** INT333 — DevOps Advance Configuration Management  
**Student:** Garv Pratap Singh (12315700)  
**University:** Lovely Professional University  
**Academic Year:** 2026–27

A small local demonstration of server health monitoring and repeatable configuration. It uses one Ubuntu environment in WSL 2, Nginx as the simulated lab web service on port 8000, Nagios Core on Apache port 8080 to check service availability and disk space, and Puppet to keep Nginx, its configuration, and the test page in the declared desired state.

> **This is a prototype for evaluation, not a production monitoring system.** Keep it local, use only authorised targets, and do not expose the Nagios interface publicly. No real student data or personally identifiable information is used.

## Architecture & Port Mapping

| Service | Technology | Port | Access URL | Role |
|---|---|---|---|---|
| **College Lab Portal** | Nginx | **8000** | <http://localhost:8000/> | Simulated lab service managed by Puppet |
| **Nagios Web Dashboard** | Apache2 | **8080** | <http://localhost:8080/nagios4/> | Continuous monitoring dashboard (stays up during outages) |

## Prerequisites

| Component | Required version | Installation |
|---|---|---|
| Windows 10/11 with WSL 2 | WSL 2.6+ | `wsl --install -d Ubuntu` |
| Ubuntu | 24.04 LTS | Standard WSL Ubuntu |
| Nginx | 1.24+ | `sudo apt install nginx` |
| Apache2 | 2.4+ | `sudo apt install apache2` (hosts Nagios) |
| Puppet | 8.x | `sudo apt install puppet` |
| Nagios Core 4 | 4.4+ | `sudo apt install nagios4` |
| Nagios Plugins | — | `sudo apt install monitoring-plugins-basic` |

## Implementation Decisions (§16)

| # | Decision | Choice |
|---|---|---|
| 1 | Environment | WSL 2 Ubuntu 24.04.3 LTS on Windows 10.0.26300.9974 |
| 2 | Web servers | Nginx for the Lab Web Service (port 8000); Apache2 for the Nagios Core Web UI (port 8080) |
| 3 | Service URL | `http://localhost:8000/` — Nagios reaches it via `check_http -p 8000` on `127.0.0.1` |
| 4 | Nagios install | Ubuntu `nagios4` package; config at `/etc/nagios4/`; plugins from `monitoring-plugins-basic` |
| 5 | Check intervals | HTTP: 1 min check, 1 min retry, 3 max attempts. Disk: 5 min check, 1 min retry, 3 max attempts |
| 6 | Additional check | Disk space via `check_disk` with warning < 20% free, critical < 10% free on `/` |
| 7 | Nagios UI auth | HTTP Digest Authentication with `nagiosadmin` user; restricted to local/private access |
| 8 | Terraform | Omitted — optional extension as defined in the synopsis |

## Quick Start (For Presentation)

Open PowerShell and enter Ubuntu:
```powershell
wsl
```

### 1. Start all services
```bash
sudo systemctl start apache2 nginx nagios4
```

### 2. Access the endpoints in your browser
- **Lab Portal:** <http://localhost:8000/>
- **Nagios Dashboard:** <http://localhost:8080/nagios4/> (Username: `nagiosadmin` / Password: `nagiosadmin`)

### 3. Apply Puppet manifest
```bash
sudo puppet apply --modulepath /mnt/c/Users/rajpu/OneDrive/Desktop/Devops2/college-lab-server-monitoring/puppet/modules -e 'include lab_service'
```

### 4. Failure & Recovery Simulation
- **Simulate crash:** `sudo systemctl stop nginx` → Nagios turns **CRITICAL (RED)** while dashboard remains accessible!
- **Recover service:** `sudo systemctl start nginx` → Nagios returns to **OK (GREEN)**.

See [docs/presentation-guide.md](docs/presentation-guide.md) for the complete presentation walkthrough.
