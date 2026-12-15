# Derived from recruiting-automation (MIT) - see ../README.md
"""Search LinkedIn via Apify (harvestapi/linkedin-profile-search) and pre-screen by years + history.

usage: python search_linkedin.py config.json [--out out] [--exclude exclude.txt]
needs APIFY_TOKEN in .env (or ENV_FILE=path).  Cost ~$0.20 per 25 Full profiles.
"""
import argparse, json, os, sys, time, urllib.parse, urllib.request
from common import load_env, load_json, years_of_experience, profile_id

API = "https://api.apify.com/v2"
ACTOR = "harvestapi~linkedin-profile-search"


def call(method, path, token, body=None):
    req = urllib.request.Request(API + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


def start(token, inp):
    return call("POST", "/acts/%s/runs" % ACTOR, token, inp)["data"]["id"]


def wait(token, run_id, timeout=900):
    t0 = time.time()
    while time.time() - t0 < timeout:
        d = call("GET", "/actor-runs/" + run_id, token)["data"]
        if d["status"] in ("SUCCEEDED", "FAILED", "ABORTED", "TIMED-OUT"):
            return d
        time.sleep(15)
    raise TimeoutError(run_id)


def items(token, ds):
    return call("GET", "/datasets/%s/items?clean=1&format=json" % ds, token)


def _txt(x):
    return (x.get("text") or "") if isinstance(x, dict) else (x or "")


def digest(p, yrs):
    loc = p.get("location")
    loc = loc.get("linkedinText", "") if isinstance(loc, dict) else (loc or "")
    name = ("%s %s" % (p.get("firstName", ""), p.get("lastName", ""))).strip()
    lines = ["## %s | id=%s | %s년 | %s" % (name, profile_id(p), yrs, loc), "headline: " + (p.get("headline") or "")]
    for e in (p.get("experience") or [])[:6]:
        desc = (e.get("description") or "").replace("\n", " ")[:220]
        lines.append("- %s | %s | %s–%s | %s" % (e.get("companyName", ""), e.get("position", ""),
                                               _txt(e.get("startDate")), _txt(e.get("endDate")) or "현재", desc))
    for ed in (p.get("education") or [])[:2]:
        lines.append("  edu: %s %s" % (ed.get("title") or ed.get("schoolName", ""), ed.get("degree", "")))
    return "\n".join(lines)


def linkedin_positions(cfg):
    selected = []
    for pos in cfg.get("positions", []):
        channels = pos.get("channels")
        if channels is None:
            selected.append(pos)
            continue
        norm = [(c or "").strip().lower() for c in channels if isinstance(c, str)]
        if "linkedin" in norm:
            selected.append(pos)
        else:
            print("skip %s: channels=%s" % (pos.get("key", "?"), channels))
    return selected


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--out", default="out")
    ap.add_argument("--exclude", default="exclude.txt")
    a = ap.parse_args()
    cfg = load_json(a.config)
    positions = linkedin_positions(cfg)
    if not positions:
        print("no linkedin positions selected (channels filtered); nothing to search")
        return
    token = load_env().get("APIFY_TOKEN") or sys.exit("APIFY_TOKEN missing in .env")
    os.makedirs(a.out, exist_ok=True)
    excl = set()
    if os.path.exists(a.exclude):
        excl = {urllib.parse.unquote(l.strip()) for l in open(a.exclude, encoding="utf-8") if l.strip()}
    sd = cfg["search_defaults"]
    bp, ip = sd.get("broad_pages", 2), sd.get("industry_pages", 1)
    runs = {}
    for pos in positions:
        base = {"profileScraperMode": "Full", "searchQuery": pos["search_query"],
                "locations": sd["locations"], "yearsOfExperienceIds": sd["yearsOfExperienceIds"],
                "functionIds": pos.get("function_ids", [])}
        runs[pos["key"]] = [start(token, dict(base, startPage=1, takePages=bp, maxItems=25 * bp))]
        if sd.get("industry_ids") and ip:
            runs[pos["key"]].append(start(token, dict(base, industryIds=sd["industry_ids"], startPage=1,
                                                      takePages=ip, maxItems=25 * ip)))
    cost = 0.0
    for pos in positions:
        k = pos["key"]
        seen, pool, total = set(), [], 0
        for rid in runs[k]:
            d = wait(token, rid)
            cost += d.get("usageTotalUsd") or 0
            if d["status"] != "SUCCEEDED":
                print("[%s] run %s %s" % (k, rid, d["status"]), file=sys.stderr)
                continue
            for p in items(token, d["defaultDatasetId"]):
                total += 1
                pid = profile_id(p)
                if not pid or pid in seen:
                    continue
                seen.add(pid)
                if urllib.parse.unquote(pid) in excl:
                    continue
                yrs = years_of_experience(p)
                if yrs is None or not (pos["min_years"] <= yrs < pos["max_years"]):
                    continue
                p["_years"] = yrs
                pool.append(p)
        json.dump(pool, open("%s/%s_pool.json" % (a.out, k), "w", encoding="utf-8"), ensure_ascii=False)
        with open("%s/%s_digest.txt" % (a.out, k), "w", encoding="utf-8") as f:
            f.write("# %s — %s\n\n" % (pos["title"], pos["jd_line"]))
            f.write("\n\n".join(digest(p, p["_years"]) for p in pool))
        print("[%s] total %d / uniq %d / pass %d" % (k, total, len(seen), len(pool)))
    print("apify cost $%.2f" % cost)


if __name__ == "__main__":
    main()
