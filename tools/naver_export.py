# -*- coding: utf-8 -*-
"""네이버 SmartEditor 등록용 패키지: 게시물별 HTML(서식 미리보기) + 순서대로 정리된 사진."""
import html, importlib.util, os, re, shutil, sys
wk = sys.argv[1]; root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("c", os.path.join(wk, "content_naver.py")); c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
out = os.path.join(wk, "naver_export"); os.makedirs(out, exist_ok=True)
HL = '<span style="background-color:#fde6d3">\\1</span>'
for p in c.POSTS:
    d = os.path.join(out, p["id"]); os.makedirs(d, exist_ok=True); parts = []; n = 0
    for block in p["body"].split("\n\n"):
        b = block.strip()
        if not b: continue
        m = re.match(r"\{\{IMG:\s*(.+?)\s*\|\s*.*?((?:assets/photos|weekly/\S+?/naver_images)/\S+?\.jpg)\}\}", b)
        if m:
            n += 1; fn = f"photo-{n:02d}.jpg"; shutil.copy(os.path.join(root, m.group(2)), os.path.join(d, fn))
            parts.append(f'<p class="img">[사진 {n}: {fn}]</p><img src="{fn}" width="600">'); continue
        e = lambda t: re.sub(r"\[\[(.+?)\]\]", HL, html.escape(t))
        if b.startswith("## "):
            h, *rest = b.split("\n", 1); parts.append(f"<h3><b>{e(h[3:])}</b></h3>")
            if rest: parts.append(f"<p>{e(rest[0])}</p>")
        elif b.startswith("> "): parts.append(f"<blockquote>{e(b[2:])}</blockquote>")
        elif b.startswith("Q. "):
            q, a = b.split("\nA. ", 1); parts.append(f"<p><b>{e(q)}</b><br>A. {e(a)}</p>")
        else: parts.append(f"<p>{e(b)}</p>")
    parts.append(f"<p>{html.escape(p['consult_lead'])}</p><p>{html.escape(c.CONSULT).replace(chr(10), '<br>')}</p>")
    page = f"""<!doctype html><meta charset="utf-8"><title>{html.escape(p['title'])}</title>
<style>body{{font-family:sans-serif;max-width:680px;margin:24px auto;line-height:1.8}} .meta{{background:#f4f4f4;padding:12px}} .img{{color:#b4471a;font-size:13px}} blockquote{{border-left:3px solid #e8701a;padding-left:12px}}</style>
<div class="meta">예약: {p['date']} {p['time']} · {p['kind']} · 대표 검색어 “{html.escape(p['keyword'])}” · 전체공개 · 검색 허용<br>제목을 복사해 제목 칸에, 아래 본문을 복사해 본문에 붙여 넣고 [사진 n] 위치에 같은 이름의 파일을 올립니다. 사진 아래 설명은 넣지 않습니다.</div>
<h1>{html.escape(p['title'])}</h1>
{''.join(parts)}"""
    open(os.path.join(d, "post.html"), "w", encoding="utf-8").write(page)
    print(p["id"], n, "photos")
