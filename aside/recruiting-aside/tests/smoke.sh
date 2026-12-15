#!/usr/bin/env bash
set -euo pipefail

# Non-interactive smoke test for recruiting-aside. No network, no --send.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TMP="$(mktemp -d "${TMPDIR:-/tmp}/ra-aside-smoke.XXXXXX")"
cleanup() { rm -rf "$TMP"; }
trap cleanup EXIT

cd "$ROOT"

echo "== smoke: py_compile =="
python3 -m py_compile scripts/*.py
echo "py_compile OK"

echo "== smoke: validate_config =="
python3 scripts/validate_config.py templates/config.minimal.example.json templates/config.example.json
echo "validate_config OK"

echo "== smoke: render_report (linkedin example) =="
mkdir -p "$TMP/out"
# render_report reads out/<pos>_pool.json for years; provide minimal pool matching example eval id
cat > "$TMP/out/fin_pool.json" <<'JSON'
[{"publicIdentifier":"gildong-hong-123abc","_years":12.0}]
JSON
cat > "$TMP/out/hr_pool.json" <<'JSON'
[]
JSON
python3 scripts/render_report.py templates/config.example.json templates/evaluation.example.json --out "$TMP/out"
test -f "$TMP/out/preview.html"
test -f "$TMP/out/payload.json"
grep -q "홍길동" "$TMP/out/preview.html"
echo "render_report linkedin OK"

echo "== smoke: render_report (jobkorea example) =="
mkdir -p "$TMP/out-jk"
python3 scripts/render_report.py templates/config.example.json templates/evaluation-jobkorea.example.json --out "$TMP/out-jk"
test -f "$TMP/out-jk/preview.html"
# Read actual id/url from the copied example to avoid guessed values.
JK_URL="$(python3 -c "import json; d=json.load(open('templates/evaluation-jobkorea.example.json')); print(d['positions']['fin'][0]['url'])")"
JK_ID="$(python3 -c "import json; d=json.load(open('templates/evaluation-jobkorea.example.json')); print(d['positions']['fin'][0]['id'])")"
grep -Fq "$JK_URL" "$TMP/out-jk/preview.html"
if grep -Fq "linkedin.com/in/${JK_ID}" "$TMP/out-jk/preview.html"; then
  echo "FAIL: jobkorea rNo was fabricated into LinkedIn URL" >&2
  exit 1
fi
echo "render_report jobkorea OK (url=$JK_URL, no linkedin.com/in/$JK_ID)"

echo "== smoke: install.sh dry-run =="
bash -n install.sh
./install.sh --dry-run --all >/dev/null
echo "install.sh dry-run OK"

echo "SMOKE PASS"
