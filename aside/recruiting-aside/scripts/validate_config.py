#!/usr/bin/env python3
# Derived from recruiting-automation (MIT) - see ../README.md
"""Validate a recruiting-automation config.json (stdlib only).

Usage: python scripts/validate_config.py path/to/config.json [more...]
Exit 0 if all OK (warnings allowed), 1 if any FAIL.
"""
from __future__ import annotations
import json, os, sys

REQUIRED_COMPANY = ["name"]
REQUIRED_POS = ["key", "title", "must", "preferred", "min_years", "max_years", "search_query"]
ALLOWED_CHANNELS = {"linkedin", "jobkorea", "saramin"}


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def validate(cfg, path):
    errs, warns = [], []
    def err(msg): errs.append(msg)
    def warn(msg): warns.append(msg)

    if not isinstance(cfg, dict):
        return ["config root must be a JSON object"], warns

    company = cfg.get("company")
    if not isinstance(company, dict):
        err("company: required object")
    else:
        for k in REQUIRED_COMPANY:
            if not company.get(k):
                err(f"company.{k}: required")

    positions = cfg.get("positions")
    if not isinstance(positions, list) or not positions:
        err("positions: required non-empty list")
    else:
        seen = set()
        for i, pos in enumerate(positions):
            ctx = f"positions[{i}]"
            if not isinstance(pos, dict):
                err(f"{ctx}: must be object")
                continue
            for k in REQUIRED_POS:
                if k not in pos:
                    err(f"{ctx}.{k}: required")
            key = pos.get("key")
            if isinstance(key, str):
                if key in seen:
                    err(f"{ctx}.key: duplicate '{key}'")
                seen.add(key)
                if not key.strip():
                    err(f"{ctx}.key: must be non-empty")
            for k in ("must", "preferred"):
                v = pos.get(k)
                if k in pos and not isinstance(v, list):
                    err(f"{ctx}.{k}: must be list")
            for k in ("min_years", "max_years"):
                v = pos.get(k)
                if k in pos and not isinstance(v, int):
                    err(f"{ctx}.{k}: must be int")
            if isinstance(pos.get("min_years"), int) and isinstance(pos.get("max_years"), int):
                if pos["min_years"] >= pos["max_years"]:
                    err(f"{ctx}: min_years must be < max_years")
            channels = pos.get("channels")
            if channels is not None:
                if not isinstance(channels, list) or not channels:
                    err(f"{ctx}.channels: must be non-empty list when present")
                else:
                    bad = [c for c in channels if c not in ALLOWED_CHANNELS]
                    if bad:
                        err(f"{ctx}.channels: invalid {bad}; allowed {sorted(ALLOWED_CHANNELS)}")
            else:
                # default linkedin is allowed (zip-style config)
                pass
            if not pos.get("search_query"):
                warn(f"{ctx}.search_query: empty (search will be weak)")
            if not pos.get("jd_line"):
                warn(f"{ctx}.jd_line: missing (report header will be sparse)")

    report = cfg.get("report")
    if not isinstance(report, dict):
        warn("report: missing (render_report.py needs report fields)")
    else:
        for k in ("greeting", "subject_template", "font_stack", "footer"):
            if not report.get(k):
                warn(f"report.{k}: missing")
    recipients = cfg.get("recipients")
    if not isinstance(recipients, dict):
        warn("recipients: missing (send will need --to/--cc)")
    sd = cfg.get("search_defaults")
    if not isinstance(sd, dict):
        warn("search_defaults: missing (LinkedIn search needs locations/yearsOfExperienceIds)")
    return errs, warns


def main(argv):
    if len(argv) < 2:
        print("usage: validate_config.py <config.json> [more...]", file=sys.stderr)
        return 2
    any_fail = False
    for path in argv[1:]:
        try:
            cfg = load(path)
        except Exception as e:
            print(f"FAIL {path}: cannot read/parse JSON: {e}")
            any_fail = True
            continue
        errs, warns = validate(cfg, path)
        for w in warns:
            print(f"WARN {path}: {w}")
        if errs:
            for e in errs:
                print(f"FAIL {path}: {e}")
            any_fail = True
        else:
            print(f"OK   {path}")
    return 1 if any_fail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
