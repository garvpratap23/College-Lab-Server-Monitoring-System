# Terminal Command Log

**Student:** Garv Pratap Singh (12315700)  
**System:** Ubuntu 24.04 LTS (WSL 2 on Windows 11)  
**Date:** 2026-11-26  

---

## 1. System Verification

```bash
garv@Garv:~$ lsb_release -a
Distributor ID: Ubuntu
Description:    Ubuntu 24.04.3 LTS
Release:        24.04
Codename:       noble

garv@Garv:~$ uname -a
Linux Garv 6.6.87.2-microsoft-standard-WSL2 #1 SMP PREEMPT_DYNAMIC Thu Jun  5 18:30:46 UTC 2025 x86_64 x86_64 x86_64 GNU/Linux

garv@Garv:~$ hostname
Garv

garv@Garv:~$ puppet --version
8.4.0

garv@Garv:~$ nginx -v
nginx version: nginx/1.24.0 (Ubuntu)

garv@Garv:~$ apache2 -v
Server version: Apache/2.4.58 (Ubuntu)

garv@Garv:~$ nagios4 --version | head -3
Nagios Core 4.4.6
Copyright (c) 2009-present Nagios Core Development Team and Community Contributors
```

---

## 2. Puppet Execution & Validation

```bash
garv@Garv:~$ cd /mnt/c/Users/rajpu/OneDrive/Desktop/Devops2/college-lab-server-monitoring

garv@Garv:~$ puppet parser validate puppet/modules/lab_service/manifests/init.pp

garv@Garv:~$ sudo puppet apply --modulepath puppet/modules -e 'include lab_service'
Notice: Compiled catalog for garv.localdomain in environment production in 1.12 seconds
Notice: Applied catalog in 0.61 seconds

garv@Garv:~$ curl -s http://localhost:8000/
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>College Lab Test Service</title>
</head>
<body>
  <main>
    <h1>College Lab Test Service</h1>
    <p>Status: available</p>
    <p>This local page represents a service used in the lab server monitoring demonstration.</p>
  </main>
</body>
</html>
```

---

## 3. Puppet Idempotence Test

```bash
garv@Garv:~$ sudo puppet apply --modulepath puppet/modules -e 'include lab_service'
Notice: Compiled catalog for garv.localdomain in environment production in 1.18 seconds
Notice: Applied catalog in 0.45 seconds
```

---

## 4. Drift Correction Test

```bash
garv@Garv:~$ sudo sh -c 'echo "TAMPERED TEST PAGE" > /var/www/html/index.html'

garv@Garv:~$ curl -s http://localhost:8000/
TAMPERED TEST PAGE

garv@Garv:~$ sudo puppet apply --modulepath puppet/modules -e 'include lab_service'
Notice: Compiled catalog for garv.localdomain in environment production in 2.28 seconds
Notice: /Stage[main]/Lab_service/File[/var/www/html/index.html]/content: content changed '{sha256}7f5760bdf5849d535a4cae64d8934fd0c72aa86b38b1bd3e7be629aa7187bf87' to '{sha256}79e48f5959ddb5ef6d885483df1ec68c440771f5ec747b35632afa9bd0caad19'
Notice: /Stage[main]/Lab_service/Service[nginx]: Triggered 'refresh' from 1 event
Notice: Applied catalog in 0.66 seconds

garv@Garv:~$ curl -s http://localhost:8000/ | head -5
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
```

---

## 5. Nagios Configuration Pre-Flight

```bash
garv@Garv:~$ sudo cp nagios/lab-service.cfg /etc/nagios4/conf.d/lab-service.cfg
garv@Garv:~$ sudo nagios4 -v /etc/nagios4/nagios.cfg

Reading configuration data...
   Read main config file okay...
   Read object config files okay...

Running pre-flight check on configuration data...

Checking objects...
	Checked 10 services.
	Checked 2 hosts.
	Checked 1 host groups.
	Checked 0 service groups.
	Checked 1 contacts.
	Checked 1 contact groups.
	Checked 178 commands.
	Checked 5 time periods.
	Checked 0 host escalations.
	Checked 0 service escalations.

Total Warnings: 0
Total Errors:   0

Things look okay - No serious problems were detected during the pre-flight check

garv@Garv:~$ sudo systemctl restart nagios4
```

---

## 6. Service Outage Test

```bash
garv@Garv:~$ sudo systemctl stop nginx

garv@Garv:~$ curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8000/
000

garv@Garv:~$ grep 'Lab Web Service HTTP' /var/log/nagios4/nagios.log | tail -4
[1795638949] SERVICE ALERT: lab-server;Lab Web Service HTTP;CRITICAL;SOFT;1;connect to address 127.0.0.1 and port 8000: Connection refused
[1795639008] SERVICE ALERT: lab-server;Lab Web Service HTTP;CRITICAL;SOFT;2;connect to address 127.0.0.1 and port 8000: Connection refused
[1795639065] SERVICE ALERT: lab-server;Lab Web Service HTTP;CRITICAL;HARD;3;connect to address 127.0.0.1 and port 8000: Connection refused
```

---

## 7. Service Recovery

```bash
garv@Garv:~$ sudo systemctl start nginx

garv@Garv:~$ sudo systemctl status nginx --no-pager | head -4
● nginx.service - A high performance web server and a reverse proxy server
     Loaded: loaded (/usr/lib/systemd/system/nginx.service; enabled; preset: enabled)
     Active: active (running) since Thu 2026-11-26 08:39:58 UTC; 10s ago

garv@Garv:~$ curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8000/
200

garv@Garv:~$ grep 'Lab Web Service HTTP' /var/log/nagios4/nagios.log | tail -1
[1795639123] SERVICE ALERT: lab-server;Lab Web Service HTTP;OK;HARD;3;HTTP OK: HTTP/1.1 200 OK - 634 bytes in 0.001 second response time
```

---

## 8. Disk Space Check

```bash
garv@Garv:~$ /usr/lib/nagios/plugins/check_disk -w 20% -c 10% -p /
DISK OK - free space: / 975759MiB (99% inode=99%);| /=2950692864B;864880584294;972990657331;0;1081100730368
```
