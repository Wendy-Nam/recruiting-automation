#!/usr/bin/env bash
set -euo pipefail

# install.sh — copy recruiting-automation skill to agent skill directories.
# Never copies secrets or runtime state.

usage() {
  cat <<'USAGE'
Usage: ./install.sh [options]

Options:
  --claude           Install to ~/.claude/skills/recruiting-automation
  --codex            Install to ~/.codex/skills/recruiting-automation and ~/.agents/skills/recruiting-automation
  --agents           Install to ~/.agents/skills/recruiting-automation
  --all              Install to Claude + Codex + ~/.agents/skills (default if no target flags)
  --target DIR       Install to DIR/recruiting-automation (DIR is the parent skills dir)
  --local DIR        Same as --target DIR (DIR is the skills parent; copies into DIR/recruiting-automation)
  --force            Overwrite existing destination
  --dry-run          Print plan only; do not copy
  -h, --help         Show this help

Notes:
  - Excludes: config.json, .env, out/, exclude.txt, __pycache__/, *.pyc, .DS_Store
  - Safe to re-run with --force for updates (your config/.env/out stay in your work dir).
USAGE
}

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_NAME="recruiting-automation"
SRC="$SCRIPT_DIR"

DO_CLAUDE=0
DO_CODEX=0
DO_AGENTS=0
FORCE=0
DRY_RUN=0
EXTRA_TARGETS=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    --claude) DO_CLAUDE=1; shift ;;
    --codex) DO_CODEX=1; shift ;;
    --agents) DO_AGENTS=1; shift ;;
    --all) DO_CLAUDE=1; DO_CODEX=1; DO_AGENTS=1; shift ;;
    --target|--local)
      [[ $# -ge 2 ]] || { echo "error: $1 requires DIR" >&2; exit 2; }
      EXTRA_TARGETS+=("$2"); shift 2 ;;
    --force) FORCE=1; shift ;;
    --dry-run) DRY_RUN=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "error: unknown option: $1" >&2; usage; exit 2 ;;
  esac
done

if [[ $DO_CLAUDE -eq 0 && $DO_CODEX -eq 0 && $DO_AGENTS -eq 0 && ${#EXTRA_TARGETS[@]} -eq 0 ]]; then
  DO_CLAUDE=1; DO_CODEX=1; DO_AGENTS=1
fi

TARGETS=()
[[ $DO_CLAUDE -eq 1 ]] && TARGETS+=("$HOME/.claude/skills/$SKILL_NAME")
[[ $DO_CODEX -eq 1 ]] && TARGETS+=("$HOME/.codex/skills/$SKILL_NAME" "$HOME/.agents/skills/$SKILL_NAME")
[[ $DO_AGENTS -eq 1 ]] && TARGETS+=("$HOME/.agents/skills/$SKILL_NAME")
if [[ ${#EXTRA_TARGETS[@]} -gt 0 ]]; then
  for t in "${EXTRA_TARGETS[@]}"; do
    # treat as skills parent dir; install into DIR/recruiting-automation
    TARGETS+=("$t/$SKILL_NAME")
  done
fi

# de-dup targets while preserving order
DEDUPED=()
for t in "${TARGETS[@]}"; do
  skip=0
  for seen in "${DEDUPED[@]:-}"; do [[ "$seen" == "$t" ]] && { skip=1; break; }; done
  [[ $skip -eq 0 ]] && DEDUPED+=("$t")
done
TARGETS=("${DEDUPED[@]}")

echo "== recruiting-automation installer =="
echo "source: $SRC"
echo "mode:   $([[ $DRY_RUN -eq 1 ]] && echo dry-run || echo install)  force=$FORCE"
echo "exclude: config.json .env out/ exclude.txt __pycache__/ *.pyc .DS_Store"
echo
echo "targets:"
for t in "${TARGETS[@]}"; do echo "  - $t"; done
echo

copy_one() {
  local dest="$1"
  if [[ -e "$dest" && $FORCE -eq 0 ]]; then
    echo "SKIP  $dest (exists; use --force to overwrite)"
    return 0
  fi
  if [[ $DRY_RUN -eq 1 ]]; then
    echo "PLAN  $dest"
    return 0
  fi
  mkdir -p "$(dirname "$dest")"
  if [[ -e "$dest" ]]; then
    rm -rf "$dest"
  fi
  mkdir -p "$dest"
  # copy contents excluding secrets/runtime
  rsync -a \
    --exclude 'config.json' \
    --exclude '.env' \
    --exclude 'out/' \
    --exclude 'exclude.txt' \
    --exclude '__pycache__/' \
    --exclude '*.pyc' \
    --exclude '.DS_Store' \
    --exclude '.git/' \
    "$SRC/" "$dest/"
  echo "OK    $dest"
}

# rsync is standard on macOS; fall back to python copy if missing
if ! command -v rsync >/dev/null 2>&1; then
  copy_one() {
    local dest="$1"
    if [[ -e "$dest" && $FORCE -eq 0 ]]; then
      echo "SKIP  $dest (exists; use --force to overwrite)"; return 0
    fi
    if [[ $DRY_RUN -eq 1 ]]; then echo "PLAN  $dest"; return 0; fi
    mkdir -p "$(dirname "$dest")"
    [[ -e "$dest" ]] && rm -rf "$dest"
    python3 - "$SRC" "$dest" <<'PY'
import os, shutil, sys
src, dst = sys.argv[1], sys.argv[2]
EXCLUDE_NAMES = {'config.json', '.env', 'exclude.txt', '.DS_Store', '.git'}
EXCLUDE_DIRS = {'out', '__pycache__'}
def ignore(dir, names):
    out = set()
    for n in names:
        if n in EXCLUDE_NAMES or n in EXCLUDE_DIRS or n.endswith('.pyc'):
            out.add(n)
    return out
shutil.copytree(src, dst, ignore=ignore)
PY
    echo "OK    $dest"
  }
fi

for t in "${TARGETS[@]}"; do
  copy_one "$t"
done

echo
echo "Next steps:"
echo "  1) cd <installed>/recruiting-automation"
echo "  2) cp templates/examples/<closest>.json config.json && cp templates/env.example .env"
echo "  3) python scripts/validate_config.py config.json"
echo "  4) Run search/eval/render per SKILL.md (never --send without explicit approval)"
echo "  5) Restart/new session so your agent picks up the skill."
