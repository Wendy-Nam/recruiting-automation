#!/usr/bin/env bash
set -euo pipefail

# Non-interactive smoke test. No network, no --send.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TMP="$(mktemp -d "${TMPDIR:-/tmp}/ra-smoke.XXXXXX")"
cleanup() { rm -rf "$TMP"; }
trap cleanup EXIT

echo "== smoke: py_compile =="
python3 -m py_compile "$ROOT"/scripts/*.py
echo "py_compile OK"

echo "== smoke: validate_config =="
python3 "$ROOT/scripts/validate_config.py" "$ROOT/templates/config.example.json" "$ROOT"/templates/examples/*.json
echo "validate_config OK"

echo "== smoke: render_report preview =="
mkdir -p "$TMP/out"
# render_report reads out/<pos>_pool.json for years; provide a minimal pool matching example eval id
cat > "$TMP/out/fin_pool.json" <<'JSON'
[{"publicIdentifier":"gildong-hong-123abc","_years":12.0}]
JSON
cat > "$TMP/out/hr_pool.json" <<'JSON'
[]
JSON
python3 "$ROOT/scripts/render_report.py" "$ROOT/templates/config.example.json" "$ROOT/templates/evaluation.example.json" --out "$TMP/out"
test -f "$TMP/out/preview.html"
test -f "$TMP/out/payload.json"
grep -q "홍길동" "$TMP/out/preview.html"
grep -q "linkedin.com/in/gildong-hong-123abc" "$TMP/out/preview.html"
echo "render_report linkedin OK"

echo "== smoke: render_report jobkorea example =="
mkdir -p "$TMP/out-jk"
python3 "$ROOT/scripts/render_report.py" "$ROOT/templates/config.example.json" "$ROOT/templates/evaluation-jobkorea.example.json" --out "$TMP/out-jk"
test -f "$TMP/out-jk/preview.html"
grep -q "https://www.jobkorea.co.kr/corp/person/find/resume/view?rNo=123456789" "$TMP/out-jk/preview.html"
if grep -q "linkedin.com/in/123456789" "$TMP/out-jk/preview.html"; then
  echo "FAIL: jobkorea rNo was fabricated into LinkedIn URL" >&2
  exit 1
fi
echo "render_report jobkorea OK"

echo "== smoke: search_linkedin channel filter (no token, jobkorea-only) =="
set +e
SEARCH_OUT="$(cd "$ROOT" && env -u APIFY_TOKEN python3 scripts/search_linkedin.py templates/examples/11-local-field-jobs.json --out "$TMP/out-sl" 2>&1)"
SEARCH_RC=$?
set -e
echo "$SEARCH_OUT"
test "$SEARCH_RC" -eq 0
echo "$SEARCH_OUT" | grep -q "skip logistics: channels="
echo "$SEARCH_OUT" | grep -q "skip driver: channels="
echo "$SEARCH_OUT" | grep -q "no linkedin positions"
echo "search_linkedin channel filter OK"

echo "== smoke: make_history_xlsx (optional openpyxl) =="
if python3 -c "import openpyxl" >/dev/null 2>&1; then
  python3 "$ROOT/scripts/make_history_xlsx.py" "$TMP/history.xlsx"
  test -s "$TMP/history.xlsx"
  echo "make_history_xlsx OK"
else
  echo "make_history_xlsx SKIP (openpyxl not installed)"
fi

echo "== smoke: install.sh dry-run =="
bash -n "$ROOT/install.sh"
"$ROOT/install.sh" --dry-run --all >/dev/null
echo "install.sh OK"

echo "SMOKE PASS"
