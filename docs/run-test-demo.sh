#!/bin/bash
set -e

systemctl stop nginx
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8000/ || true

for i in $(seq 1 14); do
    sleep 15
    STATE=$(grep -A 20 'service_description=Lab Web Service HTTP' /var/lib/nagios4/status.dat | grep 'current_state=' | tr -d '\t\r\n ')
    ATTEMPT=$(grep -A 20 'service_description=Lab Web Service HTTP' /var/lib/nagios4/status.dat | grep 'current_attempt=' | tr -d '\t\r\n ')
    STATE_TYPE=$(grep -A 20 'service_description=Lab Web Service HTTP' /var/lib/nagios4/status.dat | grep 'state_type=' | tr -d '\t\r\n ')
    OUTPUT=$(grep -A 35 'service_description=Lab Web Service HTTP' /var/lib/nagios4/status.dat | grep 'plugin_output=' | tr -d '\t\r\n')
    echo "[$(date -u +%T)] $STATE | $ATTEMPT | $STATE_TYPE | $OUTPUT"
    if [ "$STATE" = "current_state=2" ] && [ "$STATE_TYPE" = "state_type=1" ]; then
        break
    fi
done

grep -A 35 'service_description=Lab Server Disk Space' /var/lib/nagios4/status.dat | grep -E 'current_state=|plugin_output='

systemctl start nginx
systemctl status nginx --no-pager | head -5
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8000/

for i in $(seq 1 8); do
    sleep 15
    STATE=$(grep -A 20 'service_description=Lab Web Service HTTP' /var/lib/nagios4/status.dat | grep 'current_state=' | tr -d '\t\r\n ')
    OUTPUT=$(grep -A 35 'service_description=Lab Web Service HTTP' /var/lib/nagios4/status.dat | grep 'plugin_output=' | tr -d '\t\r\n')
    echo "[$(date -u +%T)] $STATE | $OUTPUT"
    if [ "$STATE" = "current_state=0" ]; then
        break
    fi
done

grep 'lab-server' /var/log/nagios4/nagios.log | tail -10
