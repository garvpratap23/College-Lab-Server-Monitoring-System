# Presentation and Demo Guide

**Project:** College Lab Server Health Monitoring  
**Student:** Garv Pratap Singh (12315700)  
**Course:** INT333 | LPU  

---

## Architecture Summary

| Service | Port | URL | Role |
|---|---|---|---|
| Lab Portal (Nginx) | 8000 | http://localhost:8000/ | Monitored web application |
| Nagios Core (Apache) | 8080 | http://localhost:8080/nagios4/ | Monitoring dashboard |

---

## 1. Setup Before Presentation

Open PowerShell and enter Ubuntu:
```powershell
wsl
```

Start the services:
```bash
sudo systemctl start apache2 nginx nagios4
```

Open two browser tabs:
- Tab 1: http://localhost:8000/
- Tab 2: http://localhost:8080/nagios4/ (login: `nagiosadmin` / `nagiosadmin`)

---

## 2. Presentation Walkthrough

### Step 1: Explain Architecture & Normal Baseline
- Tab 1 shows the lab portal running.
- Tab 2 shows Nagios with both checks green (OK):
  - Lab Web Service HTTP (checks port 8000)
  - Lab Server Disk Space (checks root partition)

### Step 2: Puppet Drift Correction
Simulate someone modifying or corrupting the web page:
```bash
sudo sh -c 'echo "PORTAL DEFACED" > /var/www/html/index.html'
```
Refresh Tab 1 (http://localhost:8000/) to show the broken page.

Run Puppet to restore the declared state:
```bash
sudo puppet apply --modulepath /mnt/c/Users/rajpu/OneDrive/Desktop/Devops2/college-lab-server-monitoring/puppet/modules -e 'include lab_service'
```
Refresh Tab 1: the original page is back.

Run the exact same Puppet command again to show idempotence (0 changes reported).

### Step 3: Outage Simulation
Stop Nginx:
```bash
sudo systemctl stop nginx
```
- Refresh Tab 1: connection refused.
- Open Tab 2 (Nagios): the dashboard stays up on port 8080.
- Click Services: `Lab Web Service HTTP` turns red (CRITICAL).
- Notice that the disk space check remains green.

### Step 4: Runbook Recovery
Restart Nginx:
```bash
sudo systemctl start nginx
```
- Refresh Tab 1: page loads immediately.
- In Nagios, click Services: status returns to OK.
- In Nagios sidebar under Reports, click Alert History to show the transition log (Soft 1, Soft 2, Hard 3, and Recovery).

---

## 3. Shutdown After Presentation

```bash
sudo systemctl stop nginx apache2 nagios4
exit
```
To shut down WSL from PowerShell:
```powershell
wsl --shutdown
```
