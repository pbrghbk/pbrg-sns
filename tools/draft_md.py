# -*- coding: utf-8 -*-
"""인스타 주간 초안(텍스트) 보고서: python3 tools/draft_md.py weekly/<주>"""
import importlib.util, os, re, sys
wk = sys.argv[1]
spec = importlib.util.spec_from_file_location("c", os.path.join(wk, "content_ig.py"))
c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
strip = lambda t: re.sub(r"\[\[(.+?)\]\]", r"**\1**", t)
out = [f"# 인스타그램 주간 초안 — {os.path.basename(wk)} 주", "",
       "| 날짜 | 시간 | 오피셜 | 페어웰 |", "|---|---|---|---|"]
days = sorted({p["date"] for p in c.POSTS})
for d in days:
    o = next(p for p in c.POSTS if p["date"] == d and p["id"][0] == "O")
    f = next(p for p in c.POSTS if p["date"] == d and p["id"][0] == "F")
    out.append(f"| {d[5:]}({o['dow']}) | {o['time']} | {o['id']} {' '.join(map(strip, o['title']))} | {f['id']} {' '.join(map(strip, f['title']))} |")
for p in c.POSTS:
    out += ["", "---", "", f"## {p['id']} · {p['date'][5:]}({p['dow']}) {p['time']} · {p['account']}",
            f"테마: {p['theme']}" + (f" · {p['type']}" if p.get('type') else ""), "",
            f"**카드 1(표지)**: {' / '.join(map(strip, p['title']))}"]
    for i, t in enumerate(p["cards"], 2):
        out.append(f"**카드 {i}**: {strip(t)}")
    out.append("**카드 6**: " + ("고정 마무리 카드(원본)" if p['id'][0] == "F" else "‘함께 사는 오늘을 더 다정하게.’ 마무리 카드"))
    if p.get("character"): out.append(f"\n일러스트 캐릭터: {p['character']}")
    out += ["", "**캡션**", "", "> " + p["caption"].replace("\n", "\n> "), "",
            f"**해시태그 답글**: {' '.join(p['hashtags'])}"]
    if p.get("fact_check"): out.append(f"\n⚠️ 확인 필요: {p['fact_check']}")
open(os.path.join(wk, "DRAFT_IG.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print("ok", len(c.POSTS))
