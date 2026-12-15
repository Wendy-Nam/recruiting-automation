# Derived from recruiting-automation (MIT) - see ../README.md
"""Shared helpers: .env loading, week label, years-of-experience."""
import datetime, json, os, re

MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}


def load_env(path=None):
    """Read KEY=VALUE lines (strips CR from Notepad edits). Real environment variables win."""
    path = path or os.environ.get("ENV_FILE", ".env")
    env = {}
    if os.path.exists(path):
        for line in open(path, encoding="utf-8-sig"):
            line = line.strip().replace("\r", "")
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    env.update({k: v for k, v in os.environ.items() if k.startswith(("APIFY_", "RECRUIT_"))})
    return env


def load_json(path):
    return json.load(open(path, encoding="utf-8"))


def week_label(d=None):
    """(month, week) for 'N월 N주차' — a week belongs to the month containing its Thursday."""
    d = d or datetime.date.today()
    thu = d + datetime.timedelta(days=3 - d.weekday())
    first = thu.replace(day=1)
    first_thu = first + datetime.timedelta(days=(3 - first.weekday()) % 7)
    return thu.month, (thu - first_thu).days // 7 + 1


def _ym(x):
    if not x:
        return None
    if isinstance(x, dict):
        if x.get("year"):
            return int(x["year"]), int(x.get("month") or 1) if str(x.get("month") or "").isdigit() else 1
        x = x.get("text") or ""
    s = str(x).strip().lower()
    if s in ("present", "현재"):
        t = datetime.date.today()
        return t.year, t.month
    m = re.search(r"(19|20)\d{2}", s)
    if not m:
        return None
    mon = next((v for k, v in MONTHS.items() if k in s), 1)
    return int(m.group(0)), mon


def years_of_experience(profile):
    """Years since the earliest experience start date (None if no dates)."""
    starts = [_ym(e.get("startDate")) for e in profile.get("experience") or []]
    starts = [s for s in starts if s]
    if not starts:
        return None
    y, m = min(starts)
    t = datetime.date.today()
    return round((t.year - y) + (t.month - m) / 12, 1)


def profile_id(p):
    pid = p.get("publicIdentifier")
    if pid:
        return pid
    return (p.get("linkedinUrl") or "").rstrip("/").rsplit("/", 1)[-1]
