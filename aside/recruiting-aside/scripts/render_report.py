# Derived from recruiting-automation (MIT) - see ../README.md
"""Render the weekly candidate e-mail from config + evaluation; optionally send it.

usage: python render_report.py config.json out/evaluation.json [--out out] [--send] [--no-rows]
                               [--to a@x.com;b@x.com] [--cc ""] [--exclude exclude.txt]
--send     POST out/payload.json to RECRUIT_MAIL_WEBHOOK (Power Automate), then append sent ids to exclude.txt
--to/--cc  override .env recipients (test mail to yourself: --to me@x.com --cc "" --no-rows)
"""
import argparse, datetime, html, json, os, re, sys, urllib.parse, urllib.request
from common import load_env, load_json, week_label

CIRCLED = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳"
GRADES = ("추천", "검토", "참고")
GRADE_COLOR = {"검토": "#6B6B6B", "참고": "#9A9A9A"}


def num(i):
    return CIRCLED[i] if i < len(CIRCLED) else "(%d)" % (i + 1)


def url_for(pid):
    return "https://www.linkedin.com/in/" + urllib.parse.quote(urllib.parse.unquote(pid), safe="-_")


def resolve_candidate_url(c):
    """Resolve display URL for a candidate.

    Rules:
    - if candidate.url is a non-empty string, use it verbatim
    - elif source is linkedin or absent, build LinkedIn URL from id
    - else (jobkorea/saramin/other without url): return "" (never fabricate LinkedIn URL)
    """
    url = c.get("url")
    if isinstance(url, str) and url.strip():
        return url.strip()
    source = (c.get("source") or "linkedin").strip().lower()
    if source in ("", "linkedin"):
        cid = c.get("id") or ""
        return url_for(cid) if cid else ""
    return ""


def profile_link_line(i, c, url):
    label = c.get("name") or c.get("id") or "(이름 없음)"
    if url:
        return '%s %s: <a href="%s" style="color:#1F5FA8">%s</a>' % (num(i), label, url, url)
    source = (c.get("source") or "").strip().lower() or "profile"
    return '%s %s: <span style="color:#888">URL 미확인 (%s)</span>' % (num(i), label, html.escape(source))


def plain(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def bullets(xs):
    return "<br>".join("• " + x for x in xs)


def table(pos, cands, years, font):
    dark, light, line = pos["color_dark"], pos["color_light"], pos["color_line"]
    td = ('style="border:1px solid %s;padding:8px;vertical-align:top;font-size:13px;line-height:1.55;'
          'font-family:%s"' % (line, font))
    th = ('style="border:1px solid %s;padding:8px;background:%s;color:#fff;text-align:left;font-size:13px;'
          'font-weight:600;font-family:%s"' % (dark, dark, font))
    counts = " / ".join("%s %d" % (g, sum(c["grade"] == g for c in cands)) for g in GRADES)
    s = ('<table width="100%%" cellpadding="0" cellspacing="0" style="border-collapse:collapse;margin:28px 0 6px"><tr>'
         '<td style="border-left:5px solid %s;background:%s;padding:10px 12px;font-family:%s">'
         '<span style="font-size:17px;font-weight:700;color:%s">%s</span>'
         '<span style="font-size:13px;color:#555">&nbsp;&nbsp;%d명 · %s</span><br>'
         '<span style="font-size:12.5px;color:#555">%s</span></td></tr></table>'
         % (dark, light, font, dark, pos["title"], len(cands), counts, pos["jd_line"]))
    s += ('<table width="100%%" cellpadding="0" cellspacing="0" style="border-collapse:collapse;table-layout:fixed;width:100%%">'
          '<colgroup><col width="12%%"><col width="36%%"><col width="29%%"><col width="23%%"></colgroup>'
          '<tr><th %s width="12%%">후보</th><th %s width="36%%">추천 사유</th>'
          '<th %s width="29%%">주요 경력/관심사</th><th %s width="23%%">특이사항</th></tr>' % (th, th, th, th))
    prev = None
    for i, c in enumerate(cands):
        g = c["grade"]
        if g != prev:
            s += ('<tr><td colspan="4" style="background:%s;border:1px solid %s;padding:5px 8px;font-size:12.5px;'
                  'font-weight:700;color:%s;font-family:%s">%s 등급</td></tr>'
                  % (light, line, GRADE_COLOR.get(g, dark), font, g))
            prev = g
        y = years.get(c.get("id") or "")
        name = "<b>%s</b>" % c["name"] if g == "추천" else c["name"]
        yr = '<br><span style="color:#888;font-size:12px">%d년</span>' % int(y) if y else ""
        notes = ["<b>지원 가능성: %s.</b>" % c["likelihood"]] + c.get("notes", [])
        style = ' style="color:#555"' if g == "참고" else ""
        s += ('<tr%s><td %s>%s<br>%s%s</td><td %s>%s</td><td %s>%s</td><td %s>%s</td></tr>'
              % (style, td, num(i), name, yr, td, bullets(c["reason"]), td, bullets(c["career"]), td, bullets(notes)))
    s += "</table>"
    s += ('<p style="margin:12px 0 4px;font-size:13px;font-weight:700;color:%s;font-family:%s">프로필 링크</p>'
          '<p style="margin:0;font-size:12.5px;line-height:1.8;font-family:%s">' % (dark, font, font))
    s += "<br>".join(profile_link_line(i, c, resolve_candidate_url(c)) for i, c in enumerate(cands))
    return s + "</p>"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("evaluation")
    ap.add_argument("--out", default="out")
    ap.add_argument("--send", action="store_true")
    ap.add_argument("--no-rows", action="store_true", help="don't append Excel rows / exclude list (retests)")
    ap.add_argument("--to")
    ap.add_argument("--cc")
    ap.add_argument("--exclude", default="exclude.txt")
    a = ap.parse_args()
    cfg, ev, env = load_json(a.config), load_json(a.evaluation), load_env()
    rep = cfg["report"]
    font = rep["font_stack"]
    os.makedirs(a.out, exist_ok=True)

    years = {}
    for pos in cfg["positions"]:
        pf = "%s/%s_pool.json" % (a.out, pos["key"])
        if os.path.exists(pf):
            years.update({p.get("publicIdentifier") or "": p.get("_years") for p in load_json(pf)})

    month, week = week_label()
    rnd = "%d월 %d주차" % (month, week)
    today = datetime.date.today().isoformat()
    total, sections, picks, rows, counts = 0, "", [], [], []
    for pos in cfg["positions"]:
        cands = sorted(ev["positions"].get(pos["key"], []), key=lambda c: GRADES.index(c["grade"]))
        assert all(c.get("id") or c.get("url") for c in cands), pos["key"] + ": candidate needs id or url"
        if not cands:
            continue
        total += len(cands)
        counts.append("%s %d명" % (pos["title"], len(cands)))
        sections += table(pos, cands, years, font)
        target = rep.get("per_position_target", 0)
        if len(cands) < target:
            sections += ('<p style="font-size:12.5px;color:#8A5A00;font-family:%s">※ 목표 %d명 중 %d명만 '
                         '확보되었습니다.</p>' % (font, target, len(cands)))
        if ev.get("top_picks", {}).get(pos["key"]):
            picks.append("<b>%s</b> %s" % (pos["title"], ev["top_picks"][pos["key"]]))
        for i, c in enumerate(cands):
            rows.append(dict(date=today, round=rnd, position=pos["title"], rank=i + 1, name=c["name"],
                             company=c.get("company", ""), years=int(years.get(c.get("id") or "") or 0),
                             reason=("[%s] " % c["grade"] + " / ".join(plain(r) for r in c["reason"]))[:250],
                             likelihood=c["likelihood"], linkedin=resolve_candidate_url(c)))
    titles = "·".join(p["title"] for p in cfg["positions"] if ev["positions"].get(p["key"]))
    subject = rep["subject_template"].format(month=month, week=week, positions=titles, count=total)
    summary = [" · ".join(counts) + " (공개 프로필/목록 기준)"]
    if picks:
        summary.append("우선 연락 추천: " + " / ".join(picks))
    if rep.get("history_sheet_url"):
        summary.append('연락 결과는 <a href="%s" style="color:#1F5FA8"><b>후보이력 엑셀</b></a>의 <b>결과</b> 칸에 '
                       '선택해 주세요. 다음 주 선별 기준에 반영됩니다.' % rep["history_sheet_url"])
    body = ('<div style="font-family:%s;font-size:14px;color:#222;line-height:1.6;max-width:1100px">'
            '<p style="margin:0 0 14px">%s</p>'
            '<table width="100%%" cellpadding="0" cellspacing="0" style="border-collapse:collapse;margin:0 0 6px"><tr>'
            '<td style="background:#F6F6F4;border:1px solid #E4E4E0;padding:12px 14px;font-size:13.5px;line-height:1.75;'
            'font-family:%s"><b>요약</b><br>%s</td></tr></table>'
            '<p style="margin:6px 0 0;font-size:12.5px;color:#666">등급: <b>추천</b> 공고 필수 충족 + 우대 다수 / '
            '<b>검토</b> 필수 충족, 일부 확인 필요 / <b>참고</b> 인접 경력, 인원 보충용 · '
            '지원 가능성 = 이직 신호 + 연봉 수준 + 출퇴근 거리(추정)</p>%s'
            '<p style="margin:28px 0 0;font-size:12px;color:#888;line-height:1.6;border-top:1px solid #E4E4E0;'
            'padding-top:10px">%s</p></div>'
            % (font, rep["greeting"], font, bullets(summary), sections, rep["footer"]))

    to = a.to if a.to is not None else env.get(cfg["recipients"]["to_env"], "")
    cc = a.cc if a.cc is not None else env.get(cfg["recipients"]["cc_env"], "")
    payload = dict(to=to, cc=cc, subject=subject, html=body, rows=[] if a.no_rows else rows)
    open(os.path.join(a.out, "preview.html"), "w", encoding="utf-8").write(body)
    json.dump(payload, open(os.path.join(a.out, "payload.json"), "w", encoding="utf-8"), ensure_ascii=False)
    n = lambda s: len([x for x in s.split(";") if x.strip()])
    print("subject: %s\ncandidates: %d, excel rows: %d\nto: %d명, cc: %d명\npreview: %s"
          % (subject, total, len(payload["rows"]), n(to), n(cc), os.path.abspath(os.path.join(a.out, "preview.html"))))

    if a.send:
        hook = env.get("RECRUIT_MAIL_WEBHOOK") or sys.exit("RECRUIT_MAIL_WEBHOOK missing in .env")
        if not n(to):
            sys.exit("no recipients (RECRUIT_TO in .env or --to)")
        req = urllib.request.Request(hook, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                                     headers={"Content-Type": "application/json"}, method="POST")
        status = urllib.request.urlopen(req, timeout=60).status
        print("webhook status %d (202 = accepted; confirm inbox / flow run history)" % status)
        if status < 300 and not a.no_rows:
            with open(a.exclude, "a", encoding="utf-8") as f:
                for pos in cfg["positions"]:
                    for c in ev["positions"].get(pos["key"], []):
                        cid = c.get("id")
                        if cid:
                            f.write(urllib.parse.unquote(cid) + "\n")


if __name__ == "__main__":
    main()
