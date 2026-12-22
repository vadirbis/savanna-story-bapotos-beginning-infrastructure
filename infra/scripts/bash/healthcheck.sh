#!/usr/bin/env bash
set -u

HEALTH_URL="http://127.0.0.1:8080/health"
SITE_URL="http://127.0.0.1:8080/"
MIN_FREE_MB=1024

echo "===== Bapoto Health Check ====="
echo "Date: $(date '+%F %T')"

ERRORS=0

echo
echo "[1] Nginx service"

if systemctl is-active --quiet nginx; then
    echo "OK: Nginx is active"
else
    echo "ERROR: Nginx is not active"
    ERRORS=$((ERRORS + 1))
fi

echo
echo "[2] Health endpoint"

if curl -fsS --max-time 10 "$HEALTH_URL"; then
    echo "OK: Health endpoint responded"
else
    echo "ERROR: Health endpoint unavailable"
    ERRORS=$((ERRORS + 1))
fi

echo
echo "[3] Website"

if curl -fsS --max-time 10 "$SITE_URL" -o /dev/null; then
    echo "OK: Website is responding"
else
    echo "ERROR: Website is unavailable"
    ERRORS=$((ERRORS + 1))
fi

echo
echo "[4] Free disk space"

FREE_MB=$(df -Pm /var/www/bapoto | awk 'NR==2 {print $4}')

echo "Available: ${FREE_MB} MB"

if [[ "$FREE_MB" -ge "$MIN_FREE_MB" ]]; then
    echo "OK: Free disk space is sufficient"
else
    echo "WARNING: Less than ${MIN_FREE_MB} MB available"
    ERRORS=$((ERRORS + 1))
fi

echo
echo "===== Result ====="

if [[ "$ERRORS" -eq 0 ]]; then
    echo "SUCCESS: All checks passed"
    exit 0
else
    echo "FAILED: $ERRORS check(s) failed"
    exit 1
fi
