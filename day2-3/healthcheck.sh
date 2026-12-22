#!/usr/bin/env bash
# healthcheck.sh — call each URL, log OK/FAIL, exit with the number of failures
set -euo pipefail

LOG_FILE="${LOG_FILE:-$HOME/mlops/day2-3/health.log}"
TIMEOUT=5

log() { echo "$(date '+%F %T') $*" | tee -a "$LOG_FILE"; }

if [[ $# -eq 0 ]]; then
  echo "usage: $0 URL [URL...]" >&2
  exit 2
fi

failures=0
for url in "$@"; do
  # -s silent, -o discard body, -w print status code; 000 = no connection
  code=$(curl -s -o /dev/null -w '%{http_code}' --max-time "$TIMEOUT" "$url" || true)
  if [[ "$code" =~ ^2 ]]; then
    log "OK   $code $url"
  else
    log "FAIL $code $url"
    failures=$((failures + 1))
  fi
done
exit "$failures"
