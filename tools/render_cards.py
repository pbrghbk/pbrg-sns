# -*- coding: utf-8 -*-
"""PBRG 인스타그램 카드 렌더러 (1080x1350, 4:5)

사용: python3 tools/render_cards.py weekly/2026-11-30 [--images DIR] [--fonts DIR]

- 배경 이미지: {images}/{POST_ID}/card-0N.jpg 가 있으면 사진/일러스트로 사용(풀블리드 크롭).
  없으면 '이미지 미확보' 표시가 들어간 검토용 플레이스홀더를 그린다(발행 금지 상태).
- 페어웰 6장: {images}/PBRG_Instagram_Closing_Card.jpg 가 있으면 원본 그대로 사용.
- 글자·로고는 이미지 위에 편집 단계에서 삽입(일러스트 생성 시 글자 미포함 원칙).
"""
import importlib.util, os, re, sys, argparse
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1350
ORANGE = (240, 122, 32)       # 텐저린 오렌지 (로고 #EC7016 계열)
WHITE = (255, 255, 255)
MARGIN = 88
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = os.path.join(ROOT, "assets/brand/pbrg_logo_horizontal_white.png")


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def parse_runs(text):
    """'[[강조]]' → [(text, highlighted)]"""
    runs, pos = [], 0
    for m in re.finditer(r"\[\[(.+?)\]\]", text):
        if m.start() > pos:
            runs.append((text[pos:m.start()], False))
        runs.append((m.group(1), True))
        pos = m.end()
    if pos < len(text):
        runs.append((text[pos:], False))
    return runs


def wrap_runs(runs, font, max_w, draw):
    """단어 단위 줄바꿈(한국어 어절). 강조 구간 유지."""
    tokens = []
    for t, hl in runs:
        for i, part in enumerate(re.split(r"( )", t)):
            if part:
                tokens.append((part, hl))
    lines, cur, cur_w = [], [], 0
    for tok, hl in tokens:
        w = draw.textlength(tok, font=font)
        if tok == " " and not cur:
            continue
        if cur_w + w > max_w and cur:
            while cur and cur[-1][0] == " ":
                cur_w -= draw.textlength(" ", font=font); cur.pop()
            lines.append(cur); cur, cur_w = [], 0
            if tok == " ":
                continue
        cur.append((tok, hl)); cur_w += w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, font, x, y, line_h, base=WHITE):
    for line in lines:
        cx = x
        for tok, hl in line:
            draw.text((cx, y), tok, font=font, fill=ORANGE if hl else base)
            cx += draw.textlength(tok, font=font)
        y += line_h
    return y


def cover_crop(img):
    r = max(W / img.width, H / img.height)
    img = img.resize((int(img.width * r + 0.5), int(img.height * r + 0.5)), Image.LANCZOS)
    l, t = (img.width - W) // 2, (img.height - H) // 2
    return img.crop((l, t, l + W, t + H))


def placeholder(kind, brief, fonts, palette):
    """이미지 미확보 검토용 배경."""
    top, bottom = palette
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for yy in range(H):
        a = yy / H
        d.line([(0, yy), (W, yy)], fill=tuple(int(top[i] * (1 - a) + bottom[i] * a) for i in range(3)))
    # 점선 프레임 + 안내
    for x0 in range(40, W - 40, 28):
        d.line([(x0, 40), (x0 + 14, 40)], fill=(255, 255, 255, 90), width=2)
        d.line([(x0, H - 40), (x0 + 14, H - 40)], fill=(255, 255, 255), width=2)
    for y0 in range(40, H - 40, 28):
        d.line([(40, y0), (40, y0 + 14)], fill=(255, 255, 255), width=2)
        d.line([(W - 40, y0), (W - 40, y0 + 14)], fill=(255, 255, 255), width=2)
    tag_f = ImageFont.truetype(fonts["semibold"], 30)
    small = ImageFont.truetype(fonts["regular"], 28)
    label = "실사진 미확보 · 검토용" if kind == "official" else "오리지널 일러스트 미확보 · 검토용"
    d.rounded_rectangle([MARGIN, 200, MARGIN + d.textlength(label, font=tag_f) + 40, 252], 26, fill=(0, 0, 0))
    d.text((MARGIN + 20, 207), label, font=tag_f, fill=WHITE)
    lines = wrap_runs([(brief, False)], small, W - 2 * MARGIN, d)
    draw_lines(d, lines, small, MARGIN, 276, 42, base=(255, 255, 255))
    return img


def bottom_gradient(img, start=0.42, strength=0.86):
    grad = Image.new("L", (1, H))
    for yy in range(H):
        a = 0 if yy < H * start else ((yy - H * start) / (H * (1 - start))) ** 1.25
        grad.putpixel((0, yy), int(255 * strength * a))
    grad = grad.resize((W, H))
    black = Image.new("RGB", (W, H), (18, 14, 12))
    return Image.composite(black, img, grad)


def soft_gradient(img, start=0.42, strength=0.86):
    """페어웰(12/14주~): 하단 그라데이션을 약하게 + 로고가 보이도록 상단을 살짝 어둡게."""
    img = bottom_gradient(img, start=start + 0.05, strength=0.74)
    g = Image.new("L", (1, H))
    for yy in range(H):
        g.putpixel((0, yy), int(120 * max(0.0, 1 - yy / 260) ** 1.6))
    return Image.composite(Image.new("RGB", (W, H), (40, 30, 24)), img, g.resize((W, H)))


def paste_logo(img, width=250, y=86):
    logo = Image.open(LOGO).convert("RGBA")
    r = width / logo.width
    logo = logo.resize((width, int(logo.height * r)), Image.LANCZOS)
    img.paste(logo, (MARGIN, y), logo)


PALETTES_OFFICIAL = [((206, 186, 160), (120, 98, 80)), ((176, 192, 196), (86, 98, 104)),
                     ((214, 196, 170), (112, 90, 70)), ((190, 180, 200), (90, 84, 104))]
PALETTES_FAREWELL = [((232, 210, 184), (150, 116, 96)), ((200, 210, 226), (96, 104, 130)),
                     ((226, 200, 196), (128, 96, 100)), ((212, 222, 200), (100, 112, 92))]


def render_post(post, out_dir, img_dir, fonts, idx, farewell_fonts=None):
    kind = "official" if post["account"] == "@petbridge_official" else "farewell"
    soft = kind == "farewell" and farewell_fonts is not None
    if soft:
        fonts = farewell_fonts
    pal = (PALETTES_OFFICIAL if kind == "official" else PALETTES_FAREWELL)[idx % 4]
    briefs = post.get("photo_brief") or post.get("scene_brief")
    os.makedirs(out_dir, exist_ok=True)
    title_f = ImageFont.truetype(fonts["bold"], 92)
    body_f = ImageFont.truetype(fonts["semibold"], 50)
    paths = []
    for n in range(1, 7):
        src = os.path.join(img_dir, post["id"], f"card-0{n}.jpg") if img_dir else None
        if n == 6 and kind == "farewell":
            closing = os.path.join(img_dir, "PBRG_Instagram_Closing_Card.jpg") if img_dir else None
            if closing and os.path.exists(closing):
                img = Image.open(closing).convert("RGB")  # 원본 그대로
            else:
                img = Image.new("RGB", (W, H), (58, 46, 40))
                d = ImageDraw.Draw(img)
                f = ImageFont.truetype(fonts["semibold"], 40)
                s = ImageFont.truetype(fonts["regular"], 32)
                d.text((MARGIN, 520), "고정 마무리 카드 자리", font=f, fill=WHITE)
                d.text((MARGIN, 584), "PBRG_Instagram_Closing_Card.jpg 원본 미확보", font=s, fill=(230, 200, 180))
                d.text((MARGIN, 630), "원본을 받으면 그대로 삽입합니다(재제작 금지).", font=s, fill=(230, 200, 180))
            p = os.path.join(out_dir, f"card-0{n}.jpg"); img.save(p, quality=90); paths.append(p)
            continue
        if src and os.path.exists(src):
            img = cover_crop(Image.open(src).convert("RGB")); has_img = True
        else:
            brief = briefs[n - 1] if n <= len(briefs) else ("6 마무리 카드 배경: 밝은 반려생활 실사진" if kind == "official" else "")
            img = placeholder(kind, brief, fonts, pal); has_img = False
        img = (soft_gradient if soft else bottom_gradient)(img, start=0.38 if n == 1 else 0.30)
        d = ImageDraw.Draw(img)
        if not (n == 6 and kind == "official"):
            paste_logo(img)
        if n == 1:
            size = 92
            while size > 60 and max(d.textlength(t.replace("[[", "").replace("]]", ""), font=ImageFont.truetype(fonts["bold"], size)) for t in post["title"]) > W - 2 * MARGIN:
                size -= 4
            title_f = ImageFont.truetype(fonts["bold"], size)
            lines = [wrap_runs(parse_runs(t), title_f, W - 2 * MARGIN, d)[0] for t in post["title"]]
            draw_lines(d, lines, title_f, MARGIN, H - 120 - 2 * 118, 118)
        elif n <= 5:
            text = post["cards"][n - 2]
            lines = wrap_runs(parse_runs(text), body_f, W - 2 * MARGIN, d)
            lh = 78
            y0 = H - 110 - lh * len(lines)
            draw_lines(d, lines, body_f, MARGIN, y0, lh)
        else:  # 오피셜 6장: 마무리 카드 제안안
            cf = ImageFont.truetype(fonts["bold"], 80)
            lines = [wrap_runs(parse_runs(t), cf, W, d)[0] for t in ["함께 사는 오늘을", "더 [[다정하게.]]"]]
            draw_lines(d, lines, cf, MARGIN, H - 140 - 2 * 104 - 70, 104)
            paste_logo(img, width=300, y=H - 175)  # 한글 텍스트 대신 로고(상단 로고는 생략)
        p = os.path.join(out_dir, f"card-0{n}.jpg"); img.save(p, quality=90); paths.append(p)
    return paths


def contact_sheet(paths, out):
    tw, th, gap = 360, 450, 12
    sheet = Image.new("RGB", (tw * 3 + gap * 4, th * 2 + gap * 3), (245, 240, 235))
    for i, p in enumerate(paths):
        im = Image.open(p).resize((tw, th), Image.LANCZOS)
        sheet.paste(im, (gap + (i % 3) * (tw + gap), gap + (i // 3) * (th + gap)))
    sheet.save(out, quality=85)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("week_dir")
    ap.add_argument("--images", default=None)
    ap.add_argument("--fonts", required=True)
    ap.add_argument("--farewell-font", default=None,
                    help="gowunbatang: 페어웰 카드에 고운바탕 + 부드러운 그라데이션 적용(12/14주~)")
    a = ap.parse_args()
    fonts = {k: os.path.join(a.fonts, f"Pretendard-{v}.otf") for k, v in
             {"bold": "Bold", "semibold": "SemiBold", "regular": "Regular"}.items()}
    ffonts = None
    if a.farewell_font == "gowunbatang":
        fd = os.path.join(ROOT, "assets/fonts")
        ffonts = {"bold": os.path.join(fd, "GowunBatang-Bold.ttf"), "semibold": os.path.join(fd, "GowunBatang-Bold.ttf"),
                  "regular": os.path.join(fd, "GowunBatang-Regular.ttf")}
    c = load_module(os.path.join(a.week_dir, "content_ig.py"), "content_ig")
    img_dir = a.images or os.path.join(a.week_dir, "source_images")
    for i, post in enumerate(c.POSTS):
        out = os.path.join(a.week_dir, "cards", f"{post['date']}_{post['id']}")
        paths = render_post(post, out, img_dir, fonts, i, ffonts)
        contact_sheet(paths, os.path.join(out, "overview.jpg"))
        print(post["id"], out)
