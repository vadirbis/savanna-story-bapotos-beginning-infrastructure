#!/usr/bin/env bash
set -Eeuo pipefail
cd /
# Bapoto PostgreSQL backup
BACKUP_DIR="/var/backups/bapoto"
DB_NAME="bapoto_stats"
TIMESTAMP="$(date +%Y-%m-%d_%H-%M-%S)"
BACKUP_FILE="${BACKUP_DIR}/${DB_NAME}_${TIMESTAMP}.dump"
LOG_FILE="${BACKUP_DIR}/backup.log"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

log "Starting database backup: ${DB_NAME}"

if ! pg_dump -Fc -d "$DB_NAME" -f "$BACKUP_FILE"; then
    rm -f "$BACKUP_FILE"
    log "ERROR: Database backup failed"
    exit 1
fi

if [[ ! -s "$BACKUP_FILE" ]]; then
    rm -f "$BACKUP_FILE"
    log "ERROR: Backup file is empty"
    exit 1
fi

chmod 600 "$BACKUP_FILE"

# Keep the 7 most recent backups
find "$BACKUP_DIR" -maxdepth 1 -type f -name "${DB_NAME}_*.dump" \
    -printf '%T@ %p\n' | sort -nr | tail -n +8 | cut -d' ' -f2- | while IFS= read -r old_backup; do
        rm -f -- "$old_backup"
    done

log "SUCCESS: Backup created: ${BACKUP_FILE}"
