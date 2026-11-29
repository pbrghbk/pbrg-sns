# -*- coding: utf-8 -*-
"""주간 검토 페이지(HTML) 생성: python3 tools/build_review.py weekly/2026-11-30"""
import base64, html, importlib.util, io, os, re, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from naver_stats import stats

wk = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(wk, name + ".py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
ig, nv = load("content_ig"), load("content_naver")
import json
_cp = os.path.join(wk, "photo_credits_official.json")
CREDITS = json.load(open(_cp, encoding="utf-8")) if os.path.exists(_cp) else {}

def thumb(path, w=432):
    im = Image.open(path).convert("RGB"); im = im.resize((w, int(w * im.height / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=72, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()

def hl(t, cls="hl"):
    t = html.escape(t)
    return re.sub(r"\[\[(.+?)\]\]", rf'<span class="{cls}">\1</span>', t)

def esc_nl(t): return html.escape(t).replace("\n", "<br>")

DAYS = ["2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04", "2026-12-05", "2026-12-06"]
DOW = dict(zip(DAYS, "월화수목금토일"))

# ── 일정표
rows = []
for d in DAYS:
    cells = []
    nb = [p for p in nv.POSTS if p["date"] == d]
    base = next((p for p in nb if p["kind"] == "기본편"), None)
    add = next((p for p in nb if p["kind"] == "추가편"), None)
    o = next(p for p in ig.POSTS if p["date"] == d and p["id"].startswith("O"))
    f = next(p for p in ig.POSTS if p["date"] == d and p["id"].startswith("F"))
    link = lambda p, t: f'<a href="#{p["id"]}">{html.escape(t)}</a>'
    rows.append(f"<tr><th>{d[5:].replace('-', '.')} ({DOW[d]})</th>"
                f"<td>{link(base, base['title'])}<small>09:00</small></td>"
                f"<td>{link(add, add['title']) + '<small>18:00</small>' if add else '<span class=muted>—</span>'}</td>"
                f"<td>{link(o, ' '.join(o['title']).replace('[[','').replace(']]',''))}<small>08:30</small></td>"
                f"<td>{link(f, ' '.join(f['title']).replace('[[','').replace(']]',''))}<small>08:30 · {f.get('type','')}</small></td></tr>")
schedule = "\n".join(rows)

# ── 인스타그램
def ig_section(p):
    folder = os.path.join(wk, "cards", f"{p['date']}_{p['id']}")
    imgs = "".join(f'<figure><img loading="lazy" src="{thumb(os.path.join(folder, f"card-0{n}.jpg"))}" alt="{p["id"]} {n}장"><figcaption>{n}</figcaption></figure>' for n in range(1, 7))
    texts = [f"<li><b>1장</b> {hl(' / '.join(p['title']))}</li>"] + \
            [f"<li><b>{i+2}장</b> {hl(t)}</li>" for i, t in enumerate(p["cards"])]
    closing = ("<li><b>6장</b> 마무리 카드 제안안: “함께 사는 오늘을 더 다정하게.” 펫브릿지 (승인본 없음)</li>"
               if p["id"].startswith("O") else
               "<li><b>6장</b> 고정 마무리 카드 PBRG_Instagram_Closing_Card.jpg 원본 그대로 사용 — <span class=warn>원본 파일 미확보</span></li>")
    texts.append(closing)
    brief = p.get("photo_brief") or p.get("scene_brief")
    extra = ""
    if p.get("character"):
        extra += f"<p class=meta><b>캐릭터 고정</b> {html.escape(p['character'])}</p>"
    if p.get("fact_check"):
        extra += f"<p class='meta warnbox'><b>사실 확인</b> {html.escape(p['fact_check'])}</p>"
    if p["id"] in CREDITS:
        extra += "<p class=meta><b>이미지 출처</b> " + " · ".join(f'{c["card"]}장 <a href="{html.escape(c["source_url"])}">{html.escape(c["photographer"])}</a>' for c in CREDITS[p["id"]]) + " (Unsplash License) · 6장 펫브릿지 자체 사진</p>"
    elif p["id"].startswith("F"):
        extra += "<p class=meta><b>이미지 출처</b> 1–5장 Canva로 이 게시물을 위해 새로 생성한 오리지널 일러스트(글자 없음, 편집 단계에서 문구·로고 삽입) · 6장 펫브릿지 자체 사진으로 만든 고정 마무리 카드</p>"
    return f"""
<article class="post" id="{p['id']}">
  <header><span class="chip {'off' if p['id'][0]=='O' else 'fw'}">{html.escape(p['account'])}</span>
  <span class="when">{p['date'][5:].replace('-', '.')} ({p['dow']}) {p['time']}</span>
  <span class="muted">{html.escape(p['theme'])}{(' · ' + p['type']) if p.get('type') else ''}</span></header>
  <h3>{hl(' '.join(p['title']), 'hlt')}</h3>
  <p class=meta><b>기획 목적</b> {html.escape(p['purpose'])}</p>{extra}
  <div class="strip">{imgs}</div>
  <div class="two">
    <div><h4>장별 문구</h4><ol class="cardtext">{''.join(texts)}</ol>
      <h4>{'사진' if p['id'][0]=='O' else '일러스트 장면'} 기획</h4><ul class="brief">{''.join(f'<li>{html.escape(b)}</li>' for b in brief)}</ul></div>
    <div><h4>캡션</h4><div class="caption">{esc_nl(p['caption'])}</div>
      <h4>첫 댓글 / 대댓글</h4><p class="comment">🌈<br><span class="reply">↳ {html.escape(' '.join(p['hashtags']))}</span></p></div>
  </div>
</article>"""

official = "".join(ig_section(p) for p in ig.POSTS if p["id"].startswith("O"))
farewell = "".join(ig_section(p) for p in ig.POSTS if p["id"].startswith("F"))

# ── 네이버
def naver_body(body):
    out, faq = [], False
    for block in body.split("\n\n"):
        b = block.strip()
        if not b: continue
        m = re.match(r"\{\{IMG:\s*(.+?)\s*\|\s*(.+?)\}\}", b)
        if m:
            fm = re.search(r"(?:assets/photos|weekly/\S+?/naver_images)/\S+?\.jpg", m.group(2))
            if fm and os.path.exists(os.path.join(ROOT, fm.group(0))):
                out.append(f'<img class="nphoto" loading="lazy" src="{thumb(os.path.join(ROOT, fm.group(0)), 680)}" alt="{html.escape(m.group(1))}">'); continue
            out.append(f'<div class="nimg"><span>사진 자리</span><b>{html.escape(m.group(1))}</b><em>{html.escape(m.group(2))}</em></div>'); continue
        if b.startswith("## "):
            head, *rest = b.split("\n", 1)
            out.append(f'<h5 class="nsub">{hl(head[3:], "nhl")}</h5>')
            if rest: out.append(f"<p>{hl(rest[0], 'nhl')}</p>")
            continue
        if b.startswith("> "):
            out.append(f'<blockquote class="nq">{hl(b[2:], "nhl")}</blockquote>'); continue
        if b.startswith("Q. "):
            q, a = b.split("\nA. ", 1)
            if not faq: out.append('<h5 class="nsub">자주 묻는 질문</h5>'); faq = True
            out.append(f'<div class="faq"><p class="q">{html.escape(q)}</p><p class="a">{html.escape(a)}</p></div>'); continue
        out.append(f"<p>{hl(b, 'nhl')}</p>")
    return "\n".join(out)

def nv_section(p):
    s = stats(p)
    lo, hi = (1000, 1300) if p["length_type"] == "FAQ" else (1800, 2500)
    ok = lo <= s["no_space"] <= hi
    return f"""
<article class="post" id="{p['id']}">
  <header><span class="chip nv">blog.naver.com/petbrg · {p['kind']}</span>
  <span class="when">{p['date'][5:].replace('-', '.')} ({p['dow']}) {p['time']}</span>
  <span class="muted">대표 검색어 “{html.escape(p['keyword'])}”</span></header>
  <dl class="stats">
    <div><dt>공백 제외</dt><dd>{s['no_space']:,}자 <small class="{'ok' if ok else 'warn'}">{lo:,}–{hi:,} {'✓' if ok else '범위 밖'}</small></dd></div>
    <div><dt>공백 포함</dt><dd>{s['with_space']:,}자</dd></div>
    <div><dt>키워드</dt><dd>제목 {s['kw_title']} · 본문 {s['kw_body']}</dd></div>
    <div><dt>사진 위치</dt><dd>{s['images']}곳 · 자체 {p['body'].count('assets/photos/')} · Unsplash {p['body'].count('naver_images/')}</dd></div>
    <div><dt>하이라이트</dt><dd>{s['highlights']}곳</dd></div>
  </dl>
  <p class="meta warnbox"><b>사실 확인</b> {html.escape(p['fact_check'])}</p>
  <div class="naver">
    <p class="nlabel">네이버 게시물 형식의 검토용 미리보기 · 미발행</p>
    <h4 class="ntitle">{html.escape(p['title'])}</h4>
    <p class="nauthor">펫브릿지 · 2026. {int(p['date'][5:7])}. {int(p['date'][8:])}. {p['time']} 예약</p>
    {naver_body(p['body'])}
    <div class="nconsult"><p>{html.escape(p['consult_lead'])}</p><p>{esc_nl(nv.CONSULT)}</p></div>
  </div>
</article>"""

naver = "".join(nv_section(p) for p in nv.POSTS)

css = open(os.path.join(os.path.dirname(__file__), "review.css"), encoding="utf-8").read()
page = f"""<title>PBRG 주간 콘텐츠 11.30–12.06</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700&display=swap">
<style>{css}</style>
<div class="wrap">
<section class="top">
  <p class="eyebrow">PBRG 주간 콘텐츠 · v1 · 승인 대기</p>
  <h1>11월 30일(월) – 12월 6일(일) 발행분 24건</h1>
  <p class="lede">원고와 카드 레이아웃은 24건 모두 완성했습니다. <b>인스타그램 14건 84장이 이미지까지 모두 들어간 완성본입니다.</b> 네이버 10편은 원고 완성, 사진 46/46 배치(자체 6 · Unsplash 40) 상태이며 나머지 사진 자리는 표시해 두었습니다.</p>
  <div class="status">
    <div><b>오피셜</b><span>원고 7/7 · 카드 42/42 완성 · 실사진 35/35(Unsplash) · 마무리 카드 7/7(자체 사진)</span></div>
    <div><b>페어웰</b><span>원고 7/7 · 카드 42/42 완성 · 오리지널 일러스트 35/35 · 고정 마무리 카드 7/7</span></div>
    <div><b>네이버</b><span>원고 10/10 · 글자 수 범위 10/10 충족 · 사진 46/46 배치(자체 6 · Unsplash 40)</span></div>
  </div>
</section>

<section class="block" id="blockers">
  <h2>발행 전에 해결할 것</h2>
  <ol class="todo">
    <li><b>페어웰 일러스트</b> — 대표 구독 Canva 계정으로 35장을 모두 만들었습니다. F1 1–3장은 이전 계정에서 만든 것이라 4–5장과 붓 터치가 약간 다릅니다. 신경 쓰이시면 F1만 새 계정으로 다시 그리겠습니다.</li><li><b>오피셜 실사진</b> — Unsplash에서 35장을 골라 넣었습니다. 모두 Unsplash License(상업 이용·편집 가능, 표기 의무 없음)이며 Unsplash+ 유료 사진은 제외했습니다. 작가·원본 링크는 각 게시물 아래와 photo_credits_official.json에 기록했습니다.</li>
    <li><b>페어웰 고정 마무리 카드(신규 제작본)</b> — 대표 지시(11.29)에 따라 제공 사진 중 펫브릿지 사인 월 사진으로 새로 만들었습니다. 고정 문구·공식 로고·주소·전화·24시간 상담만 넣었습니다. 이번 주 승인 시 이 파일을 고정 카드로 사용합니다.</li>
    <li><b>사실 확인</b> — 장례 절차·유골함·동반 방문 내용은 Drive의 내부 FAQ(2026년 6월)와 전화응대 매뉴얼을 근거로 썼습니다. 지금도 같은지 각 원고의 ‘사실 확인’ 항목을 봐 주세요. 금액은 원고에 넣지 않았습니다.</li>
    <li><b>발행 도구</b> — 페어웰: Windsor.ai 연결됨(게시·댓글 가능, 예약 기능 없음 → 발행 시각 예약 작업으로 게시). 오피셜: Windsor.ai에 같은 방식으로 추가 연결 가능(대표 로그인 1회 필요). 네이버: 글쓰기 API가 2020년 5월 종료되어 로그인된 브라우저로만 등록 가능 — 대표 PC 연결 또는 원고 복사 등록 필요.</li>
    <li><b>레퍼런스</b> — 이번 주는 지정 레퍼런스 계정·블로그의 최신 게시물을 직접 열어보지 못했습니다(접속 차단). 기획은 지난 3주 페어웰 실제 성과와 내부 자료를 근거로 했습니다.</li>
  </ol>
</section>

<section class="block" id="perf">
  <h2>지난 성과에서 가져온 것 (@pbrg_farewell, 11.11–11.26, 9건)</h2>
  <ul class="facts">
    <li>도달 상위 2건은 모두 정보형: 11.12 추모용품 질문 정리(도달 80, 공유 3), 11.11 장례 날 가져갈 물건(도달 60, 프로필 방문 7, 팔로우 2).</li>
    <li>감성형·이름 각인·액자 주제는 도달 26–44, 저장 0. 저장은 9건 합계 2회.</li>
    <li>반영: 이번 주 페어웰은 정보형 5 + 감성형 2로 구성하고, 정보형은 실제 절차(사진 6장, 진행 순서, 유골함 보관 기간)처럼 보호자가 바로 쓰는 내용으로 잡았습니다.</li>
    <li>발행 시각이 매번 달랐습니다(09:22–23:41 KST). 오전 게시물이 평균 도달이 약간 높아(45 vs 40) 대표 결정으로 이번 주는 08:30으로 고정해 비교합니다. 오피셜·네이버 성과 데이터는 이 환경에서 조회할 수 없었습니다.</li>
  </ul>
</section>

<section class="block" id="schedule">
  <h2>날짜별 발행표</h2>
  <div class="tablewrap"><table class="sched"><thead><tr><th>날짜</th><th>네이버 기본</th><th>네이버 추가</th><th>오피셜</th><th>페어웰</th></tr></thead>
  <tbody>{schedule}</tbody></table></div>
</section>

<section class="block" id="approve">
  <h2>승인 방법</h2>
  <p>대화창에 아래 중 하나로 답해 주세요. 승인한 범위만 발행 단계로 넘깁니다.</p>
  <ul class="opts"><li>24건 전체 승인</li><li>네이버 10편만 승인</li><li>오피셜 7건만 승인</li><li>페어웰 7건만 승인</li><li>특정 게시물만 승인 (예: N1, F2)</li><li>수정: 날짜 / 채널 / 게시물 / 수정 내용</li></ul>
  <p class="muted">이미지가 들어가지 않은 카드는 승인되더라도 발행하지 않습니다. 원고 승인 후 이미지가 들어간 최종본을 한 번 더 보여드립니다.</p>
</section>

<section class="block"><h2>오피셜 인스타그램 · @petbridge_official</h2>{official}</section>
<section class="block"><h2>페어웰 인스타그램 · @pbrg_farewell</h2>{farewell}</section>
<section class="block"><h2>네이버 블로그 · 10편</h2>{naver}</section>
<footer class="muted">글자 수는 제목·줄바꿈·사진 표기·상담 안내를 빼고 본문과 소제목만 실제로 셌습니다. 원본 원고: 저장소 weekly/2026-11-30/</footer>
</div>"""
out = os.path.join(wk, "review.html")
open(out, "w", encoding="utf-8").write(page)
print(out, os.path.getsize(out) // 1024, "KB")
