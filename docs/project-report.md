# College Lab Server Health Monitoring Using Nagios and Puppet

**Course:** INT333: DevOps Advance Configuration Management  
**Student Name:** Garv Pratap Singh  
**Registration Number:** 12315700  
**Faculty Mentor:** Manpreet Kaur (UID 31602)  
**University:** Lovely Professional University  
**Academic Year:** 2026–27  

---

## 1. Project Overview

In our university computer labs, students rely on local services such as internal file shares and web portals. When a server goes down or runs out of disk space, students usually report it only after class time is already lost. 

This project sets up a local monitoring and configuration system to solve that issue on a single simulated lab server:
- Puppet keeps the web service package, config files, and web pages in the declared state.
- Nagios Core monitors the service availability (HTTP on port 8000) and root disk space.
- An outage is simulated by stopping the web service, Nagios detects the failure, and the administrator recovers the service using a documented runbook.

---

## 2. System Architecture

The project runs on a Windows 11 laptop using WSL 2 with Ubuntu 24.04 LTS.

```
Windows 11 Laptop
└── WSL 2 (Ubuntu 24.04 LTS)
    ├── Nginx (Port 8000) -> Simulated Lab Web Service (managed by Puppet)
    ├── Apache2 (Port 8080) -> Hosts the Nagios Core Web UI
    └── Nagios Core 4.4.6 -> Monitoring engine running active checks
```

Nginx was placed on port 8000 and Apache on port 8080 so that stopping the lab service during an outage does not take down the Nagios monitoring dashboard itself.

| Component | Software | Port | Role |
|---|---|---|---|
| Lab Server | Ubuntu 24.04 on WSL 2 | - | Simulated local server |
| Lab Web Service | Nginx 1.24.0 | 8000 | The monitored web application |
| Configuration Manager | Puppet 8.4.0 | - | Applies local manifests and fixes drift |
| Monitoring System | Nagios Core 4.4.6 | 8080 | Runs check plugins and shows status dashboard |

---

## 3. Implementation

### 3.1 Puppet Configuration
Puppet runs locally using `puppet apply` without needing a Puppet master server. The manifest manages Nginx, its site configuration on port 8000, and the test page `/var/www/html/index.html`.

```puppet
class lab_service {
  package { 'nginx':
    ensure => installed,
  }

  file { '/etc/nginx/sites-available/lab-service.conf':
    ensure  => file,
    source  => 'puppet:///modules/lab_service/lab-service-nginx.conf',
    owner   => 'root',
    group   => 'root',
    mode    => '0644',
    require => Package['nginx'],
  }

  file { '/etc/nginx/sites-enabled/lab-service.conf':
    ensure  => link,
    target  => '/etc/nginx/sites-available/lab-service.conf',
    require => File['/etc/nginx/sites-available/lab-service.conf'],
  }

  file { '/etc/nginx/sites-enabled/default':
    ensure => absent,
  }

  file { '/var/www/html/index.html':
    ensure  => file,
    source  => 'puppet:///modules/lab_service/index.html',
    owner   => 'www-data',
    group   => 'www-data',
    mode    => '0644',
    require => Package['nginx'],
  }

  service { 'nginx':
    ensure    => running,
    enable    => true,
    require   => [
      Package['nginx'],
      File['/etc/nginx/sites-enabled/lab-service.conf'],
      File['/etc/nginx/sites-enabled/default'],
    ],
    subscribe => [
      File['/var/www/html/index.html'],
      File['/etc/nginx/sites-available/lab-service.conf'],
    ],
  }

  service { 'apache2':
    ensure => running,
    enable => true,
  }
}
```

### 3.2 Nagios Checks
Nagios object configuration is located in `nagios/lab-service.cfg`:
- **Host check:** `check-host-alive` against `127.0.0.1`.
- **HTTP check:** `check_http -p 8000` checking the Nginx test page every minute with 3 retries.
- **Disk space check:** `check_local_disk` checking `/` every 5 minutes. Warning threshold is set at 20% free and critical at 10% free.

---

## 4. Test Results

| Test ID | Description | Result | Output Summary |
|---|---|---|---|
| T-01 | Start environment and verify tools | Pass | Ubuntu 24.04, Puppet 8.4.0, Nginx 1.24, Nagios 4.4.6 verified |
| T-02 | First Puppet apply | Pass | Nginx configured, test page deployed, service running |
| T-03 | Second Puppet apply (idempotence) | Pass | Catalog compiled with 0 changes reported |
| T-04 | Drift correction | Pass | Modified index.html manually; Puppet restored it to original content |
| T-05 | Nagios pre-flight and dashboard | Pass | `nagios4 -v` returned 0 errors and 0 warnings; dashboard showed OK |
| T-06 | Controlled outage detection | Pass | Stopped Nginx; Nagios reported Soft 1 -> Soft 2 -> Hard 3 CRITICAL |
| T-07 | Service recovery via runbook | Pass | Started Nginx; portal reachable and Nagios returned to OK |
| T-08 | Disk space check | Pass | Reported 99% free disk space (healthy, within thresholds) |
| T-09 | Reproducibility | Pass | Clean execution followed from README |

---

## 5. Outage and Recovery Observations

When Nginx was stopped (`systemctl stop nginx`):
1. `http://localhost:8000/` immediately showed connection refused.
2. Nagios detected the failed check and logged `CRITICAL; SOFT; 1`.
3. Nagios retried every 60 seconds. On the third failure, it committed `CRITICAL; HARD; 3`.
4. The disk space check remained green during the web outage, showing independent check evaluation.
5. After running `systemctl start nginx`, the page loaded again and Nagios logged `OK; HARD; 3`.

---

## 6. Limitations

- Both the monitored service and Nagios run inside the same WSL 2 instance on one laptop. In production, Nagios would sit on an independent physical or virtual server.
- Email and SMS notifications were disabled (`notifications_enabled 0`) to keep the prototype local and self-contained.
- The disk space check was verified against live disk usage without artificially filling up the drive to prevent accidental system corruption.

---

## 7. Future Work

- Expanding the setup to monitor multiple lab client machines using NRPE (Nagios Remote Plugin Executor).
- Adding automatic remediation using Nagios event handlers to restart failed services.
- Adding alerting through Telegram or email.
