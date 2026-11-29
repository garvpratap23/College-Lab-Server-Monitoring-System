#!/usr/bin/env python3

import smtplib
import subprocess
import sys
import os
from email.mime.text import MIMEText
from datetime import datetime

ENV_FILE = "/etc/nagios4/alert.env"
if os.path.exists(ENV_FILE):
    with open(ENV_FILE) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = os.environ.get("NAGIOS_ALERT_EMAIL", "rajputgarv2303@gmail.com")
APP_PASSWORD = os.environ.get("NAGIOS_ALERT_PASSWORD", "")
RECIPIENT = os.environ.get("NAGIOS_ALERT_RECIPIENT", SENDER_EMAIL)

if len(sys.argv) < 6:
    print("Usage: send-alert.py <notification_type> <host> <service> <state> <output>")
    sys.exit(1)

notif_type = sys.argv[1]
host = sys.argv[2]
service = sys.argv[3]
state = sys.argv[4]
output = sys.argv[5]
timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

if state == "CRITICAL":
    fix_steps = """
How to fix this:
1. Open your WSL terminal
2. Check config: sudo nginx -t
3. Start service: sudo systemctl start nginx
4. Verify: curl -I http://localhost:8000/
"""
    short_fix = "Fix: Run 'sudo nginx -t' and 'sudo systemctl start nginx'"
elif state == "WARNING":
    fix_steps = """
Action needed:
1. Check disk usage: df -h /
2. Clear old logs: sudo journalctl --vacuum-time=7d
"""
    short_fix = "Fix: Run 'df -h /' and clear old logs"
else:
    fix_steps = "\nNo action needed. Service has recovered."
    short_fix = "Service has recovered and is back to OK."

subject = f"[Nagios {notif_type}] {service} on {host} is {state}"

body = f"""Nagios Monitoring Alert
{'='*40}

Notification Type : {notif_type}
Host              : {host}
Service           : {service}
State             : {state}
Time              : {timestamp}

Plugin Output:
{output}
{fix_steps}
{'='*40}
Sent by Nagios Core - College Lab Server Monitoring System
"""

LOGFILE = "/var/log/nagios4/lab-alerts.log"
with open(LOGFILE, "a") as log:
    log.write(f"[{timestamp}] {notif_type}: {service} on {host} is {state}\n")
    log.write(f"[{timestamp}] Output: {output}\n")

ps_exe = "/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe"
if os.path.exists(ps_exe):
    icon = "Error" if state == "CRITICAL" else ("Warning" if state == "WARNING" else "Info")
    safe_title = f"Nagios {notif_type}: {service} ({state})".replace("'", "")
    safe_msg = f"{output} | {short_fix}".replace("'", "").replace("\n", " ")[:240]
    ps_script = (
        "Add-Type -AssemblyName System.Windows.Forms; "
        "$n = New-Object System.Windows.Forms.NotifyIcon; "
        "$n.Icon = [System.Drawing.SystemIcons]::" + icon + "; "
        "$n.BalloonTipIcon = '" + icon + "'; "
        "$n.BalloonTipTitle = '" + safe_title + "'; "
        "$n.BalloonTipText = '" + safe_msg + "'; "
        "$n.Visible = $true; "
        "$n.ShowBalloonTip(10000); "
        "Start-Sleep -Seconds 2; "
        "$n.Dispose()"
    )
    try:
        subprocess.run([ps_exe, "-NoProfile", "-Command", ps_script], timeout=10, capture_output=True)
    except Exception:
        pass

if not APP_PASSWORD:
    with open(LOGFILE, "a") as log:
        log.write(f"[{timestamp}] Email skipped: NAGIOS_ALERT_PASSWORD not set in /etc/nagios4/alert.env\n")
    print("Alert logged and desktop notification sent. Email skipped (no app password in /etc/nagios4/alert.env).")
    sys.exit(0)

msg = MIMEText(body)
msg["Subject"] = subject
msg["From"] = SENDER_EMAIL
msg["To"] = RECIPIENT

try:
    server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
    server.starttls()
    server.login(SENDER_EMAIL, APP_PASSWORD)
    server.sendmail(SENDER_EMAIL, [RECIPIENT], msg.as_string())
    server.quit()
    with open(LOGFILE, "a") as log:
        log.write(f"[{timestamp}] Email sent to {RECIPIENT}\n")
    print(f"Alert email sent to {RECIPIENT}")
except Exception as e:
    with open(LOGFILE, "a") as log:
        log.write(f"[{timestamp}] Email failed: {e}\n")
    print(f"Email send failed: {e}")
    sys.exit(1)
