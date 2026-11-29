#!/bin/bash

LOGFILE="/var/log/nagios4/lab-recovery.log"
SERVICE_STATE="$1"
STATE_TYPE="$2"
ATTEMPT="$3"

TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

echo "[$TIMESTAMP] Handler triggered: state=$SERVICE_STATE type=$STATE_TYPE attempt=$ATTEMPT" >> "$LOGFILE"

if [ "$SERVICE_STATE" = "CRITICAL" ]; then
    if [ "$STATE_TYPE" = "SOFT" ]; then
        echo "[$TIMESTAMP] Soft recovery attempt $ATTEMPT: restarting nginx..." >> "$LOGFILE"
        /usr/bin/sudo /usr/bin/systemctl restart nginx >> "$LOGFILE" 2>&1
        RESULT=$?
        if [ $RESULT -eq 0 ]; then
            echo "[$TIMESTAMP] Nginx restarted successfully on soft attempt $ATTEMPT" >> "$LOGFILE"
        else
            echo "[$TIMESTAMP] Nginx restart failed on soft attempt $ATTEMPT (exit $RESULT)" >> "$LOGFILE"
        fi
    fi

    if [ "$STATE_TYPE" = "HARD" ]; then
        echo "[$TIMESTAMP] HARD CRITICAL reached after $ATTEMPT attempts. Auto-recovery failed." >> "$LOGFILE"
        echo "[$TIMESTAMP] Attempting final restart of nginx..." >> "$LOGFILE"
        /usr/bin/sudo /usr/bin/systemctl restart nginx >> "$LOGFILE" 2>&1
        RESULT=$?
        if [ $RESULT -eq 0 ]; then
            echo "[$TIMESTAMP] Final restart succeeded." >> "$LOGFILE"
        else
            echo "[$TIMESTAMP] Final restart FAILED. Manual intervention required." >> "$LOGFILE"
        fi
    fi
fi

if [ "$SERVICE_STATE" = "OK" ]; then
    echo "[$TIMESTAMP] Service recovered. State is OK." >> "$LOGFILE"
fi
