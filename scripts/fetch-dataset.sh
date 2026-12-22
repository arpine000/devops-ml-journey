#!/usr/bin/env bash
# fetch-dataset.sh: download the Telco churn CSV, validate it, log the result.
# Exit codes: 0 ok, 1 download failed, 2 validation failed, 3 already running.
set -euo pipefail

# Folder of this script, then one level up = repo root. Works from any cwd (and from cron).
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
URL="${DATASET_URL:-https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv}"
DATA_DIR="$REPO_DIR/data/raw"
DEST="$DATA_DIR/telco-churn.csv"
LOG_FILE="$REPO_DIR/logs/fetch-dataset.log"
EXPECTED_HEADER_START="customerID,gender,SeniorCitizen"
MIN_ROWS=7000

mkdir -p "$DATA_DIR" "$(dirname "$LOG_FILE")"

log()  { printf '%s [%s] %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$1" "$2" | tee -a "$LOG_FILE"; }
fail() { log ERROR "$1"; exit "${2:-1}"; }          # fail "message" exit_code

# Only one run at a time: fd 9 holds a lock file; -n = give up at once if locked.
exec 9>"$DATA_DIR/.fetch.lock"
flock -n 9 || fail "another run is in progress" 3

# Temp file next to the destination; deleted on any exit (success or failure).
tmp="$(mktemp "$DATA_DIR/.download.XXXXXX")"
trap 'rm -f "$tmp"' EXIT

log INFO "downloading $URL"
# -f: HTTP 4xx/5xx = failure   -sS: quiet but show errors   -L: follow redirects
curl -fsSL --retry 3 --retry-delay 5 --max-time 60 -o "$tmp" "$URL" \
  || { rc=$?; fail "download failed (curl exit $rc)" 1; }


# TODO 1: fail with code 2 if "$tmp" is empty           (hint: [[ -s file ]])
touch empty.txt; [[ -s empty.tct ]] && echo "has data" || echo "empty"
echo hi > x.txt; [[ -s x.txt ]] && echo "has data" || echo "empty"

# TODO 2: read the first line, strip a possible \r, and fail with code 2
#         if it does not start with $EXPECTED_HEADER_START
#         (hint: [[ "$header" == "$EXPECTED_HEADER_START"* ]])
header="$(head -n 1 "$tmp" | tr -d '\r')"
[[ "$header" == "$EXPECTED_HEADER_START"* ]] || fail "unexpected header: ${header:0:60}" 2

# TODO 3: rows = line count minus the header; fail with code 2 if rows < MIN_ROWS
#         (hint: $(( $(wc -l < "$tmp") - 1 )) and (( rows >= MIN_ROWS )))

rows=$(( $(wc -l < "$tmp") - 1 ))
(( rows >= MIN_ROWS )) || fail "only $rows data rows (expected >= $MIN_ROWS)" 2

chmod 644 "$tmp"          # mktemp creates 0600 files; make the dataset readable
mv "$tmp" "$DEST"         # same filesystem = atomic rename: readers see old or new, never half

# TODO 4: log an OK line with rows, size in bytes (stat -c %s) and the first
#         12 characters of the sha256 (sha256sum ... | cut -c1-12)
