#!/usr/bin/env bash
set -Eeuo pipefail

BASE_DIR="/var/www/bapoto"
RELEASES_DIR="$BASE_DIR/releases"
CURRENT_LINK="$BASE_DIR/current"
HEALTH_URL="http://127.0.0.1:8080/health"
SITE_URL="http://127.0.0.1:8080/"

log() {
    echo "[$(date '+%F %T')] $*"
}

if [[ $# -ne 1 ]]; then
    echo "Использование: $0 /var/www/bapoto/releases/ИМЯ_РЕЛИЗА"
    exit 1
fi

RELEASE_DIR="$(realpath -e "$1")"

if [[ "$RELEASE_DIR" != "$RELEASES_DIR/"* ]]; then
    echo "Ошибка: релиз должен находиться в $RELEASES_DIR"
    exit 1
fi

if [[ ! -f "$RELEASE_DIR/index.html" ]]; then
    echo "Ошибка: в каталоге релиза отсутствует index.html"
    exit 1
fi

PREVIOUS_RELEASE=""
if [[ -L "$CURRENT_LINK" ]]; then
    PREVIOUS_RELEASE="$(readlink -f "$CURRENT_LINK")"
fi

TMP_LINK="$BASE_DIR/current.new"

log "Подготовка релиза: $RELEASE_DIR"

rm -f "$TMP_LINK"
ln -s "$RELEASE_DIR" "$TMP_LINK"
mv -Tf "$TMP_LINK" "$CURRENT_LINK"

log "Проверка health endpoint..."

if ! curl -fsS --max-time 10 "$HEALTH_URL" >/dev/null; then
    log "Ошибка healthcheck. Выполняется откат."

    if [[ -n "$PREVIOUS_RELEASE" ]]; then
        ln -s "$PREVIOUS_RELEASE" "$TMP_LINK"
        mv -Tf "$TMP_LINK" "$CURRENT_LINK"
    else
        rm -f "$CURRENT_LINK"
    fi

    exit 1
fi

log "Проверка главной страницы..."

if ! curl -fsS --max-time 10 "$SITE_URL" >/dev/null; then
    log "Ошибка главной страницы. Выполняется откат."

    if [[ -n "$PREVIOUS_RELEASE" ]]; then
        ln -s "$PREVIOUS_RELEASE" "$TMP_LINK"
        mv -Tf "$TMP_LINK" "$CURRENT_LINK"
    else
        rm -f "$CURRENT_LINK"
    fi

    exit 1
fi

log "Развёртывание успешно завершено."
log "Активный релиз: $(readlink -f "$CURRENT_LINK")"
