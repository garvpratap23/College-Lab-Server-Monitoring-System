# Demonstration Workflow

## 1. Configure the Simulated Server

Apply the `lab_service` Puppet module. It ensures Nginx is installed and running on port 8000, and places the declared test page in `/var/www/html/index.html`. Applying the same module again leaves the machine in the same desired state.

```bash
puppet parser validate puppet/modules/lab_service/manifests/init.pp
sudo puppet apply --modulepath puppet/modules -e 'include lab_service'
curl -s http://localhost:8000/
```

## 2. Prove Idempotence and Drift Correction

```bash
sudo puppet apply --modulepath puppet/modules -e 'include lab_service'

sudo sh -c 'echo "TAMPERED" > /var/www/html/index.html'
curl -s http://localhost:8000/

sudo puppet apply --modulepath puppet/modules -e 'include lab_service'
curl -s http://localhost:8000/
```

## 3. Configure Monitoring

Install `nagios/lab-service.cfg` into Nagios:

- **Lab Web Service HTTP** — watches the Nginx test page on port 8000 every minute
- **Lab Server Disk Space** — checks root filesystem free space every 5 minutes

```bash
sudo install -m 0644 nagios/lab-service.cfg /etc/nagios4/conf.d/lab-service.cfg
sudo nagios4 -v /etc/nagios4/nagios.cfg
sudo systemctl restart nagios4
```

## 4. Record a Healthy Baseline

Open `http://localhost:8080/nagios4/` in your browser. Record the healthy `OK` state for both checks.

## 5. Simulate a Failure

Stop Nginx from the terminal:

```bash
sudo systemctl stop nginx
```

Nagios retries the HTTP check 3 times:
- Soft CRITICAL (1/3) → Soft CRITICAL (2/3) → Hard CRITICAL (3/3)

The Nagios web UI stays online on port 8080, while the monitored service check turns red. Disk space check remains OK.

## 6. Recover the Service

Start Nginx:

```bash
sudo systemctl start nginx
sudo systemctl status nginx --no-pager
curl -s http://localhost:8000/
```

Within 1 minute, Nagios registers the recovery and returns to `OK`.
