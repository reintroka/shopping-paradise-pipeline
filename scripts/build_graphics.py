# -*- coding: utf-8 -*-
"""쇼핑의천국 골드 럭셔리 디자인 시스템 v2 (2026-08-27, 로컬 세션에서 확정된 v15 이식).

로컬 세션에서 크래시줌+플래시 컷, 골드 포일 타이틀(Noto Serif KR), 유리질감
스펙카드+아이콘, 스텝배지, 제품 그림자+리플렉션, 비네트, AI고지 태그, CTA
펄스버튼, 세이프존 자막 배치까지 확정한 디자인(project memory
`project_shoppingparadise_youtube.md` 2026-08-27 항목 참고)을 그대로 재현.
기존 v1(2026-08-26, hook_title 리본+단순 카드)에서 교체됨.

사용법: 다른 스크립트에서 build_all(**kwargs) 호출.
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
FONT_SERIF = ASSETS / "fonts" / "NotoSerifKR-VF.ttf"
LOGO_PATH = ASSETS / "logo" / "channel_logo.png"

W, H = 1080, 1920
CREAM = (246, 239, 226, 255)
GOLD = (168, 124, 58, 255)
GOLD_DEEP = (140, 100, 45, 255)
GOLD_LIGHT = (205, 168, 108, 255)
CHARCOAL = (40, 34, 27, 255)

# 레이아웃 좌표 (세이프존 확보된 배치 그대로 이식)
LOGO_XY = (40, 50)
AI_TAG_XY = (40, 210)
TITLE_XY = (90, 264)
CARD_X = 104
CAPTION_X = 80
CTA_CAPTION_Y = 1400
CTA_BUTTON_Y = 1500

ICON_ORDER = ["cpu", "storage", "display"]


def sfont(size, weight="Regular"):
    f = ImageFont.truetype(str(FONT_SERIF), size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def draw_tracked(draw_target, xy, text, fnt, fill, tracking, stroke_width=0, stroke_fill=None):
    x, y = xy
    for ch in text:
        draw_target.text((x, y), ch, font=fnt, fill=fill, stroke_width=stroke_width, stroke_fill=stroke_fill)
        x += draw_target.textlength(ch, font=fnt) + tracking
    return x


def tracked_width(text, fnt, tracking):
    tmp = Image.new("RGBA", (10, 10))
    d0 = ImageDraw.Draw(tmp)
    return sum(d0.textlength(c, font=fnt) + tracking for c in text) - tracking


# ---------- 아이콘 ----------
def icon_cpu(size=64, color=GOLD_DEEP):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    m = size * 0.22
    d.rounded_rectangle([m, m, size - m, size - m], radius=4, outline=color, width=4)
    inner = size * 0.34
    d.rectangle([inner, inner, size - inner, size - inner], outline=color, width=3)
    pin_len = size * 0.12
    for i in range(3):
        t = m + (size - 2 * m) * (i + 0.5) / 3
        d.line([(t, m - pin_len), (t, m)], fill=color, width=3)
        d.line([(t, size - m), (t, size - m + pin_len)], fill=color, width=3)
        d.line([(m - pin_len, t), (m, t)], fill=color, width=3)
        d.line([(size - m, t), (size - m + pin_len, t)], fill=color, width=3)
    return im


def icon_storage(size=64, color=GOLD_DEEP):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    w = size * 0.74
    h = size * 0.22
    x0 = (size - w) / 2
    gap = size * 0.1
    y1 = size * 0.22
    y2 = y1 + h + gap
    for y in (y1, y2):
        d.rounded_rectangle([x0, y, x0 + w, y + h], radius=6, outline=color, width=4)
        d.ellipse([x0 + w * 0.62, y + h * 0.32, x0 + w * 0.62 + h * 0.36, y + h * 0.68], fill=color)
    return im


def icon_display(size=64, color=GOLD_DEEP):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    w = size * 0.78
    h = size * 0.52
    x0 = (size - w) / 2
    y0 = size * 0.14
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=5, outline=color, width=4)
    cx = size / 2
    d.line([(cx, y0 + h), (cx, y0 + h + size * 0.14)], fill=color, width=4)
    sw = size * 0.26
    d.line([(cx - sw / 2, y0 + h + size * 0.14), (cx + sw / 2, y0 + h + size * 0.14)], fill=color, width=4)
    return im


ICONS = {"cpu": icon_cpu, "storage": icon_storage, "display": icon_display}


def build_bg(out_dir: Path, seed=11):
    import random
    random.seed(seed)
    bg = Image.new("RGBA", (W, H), CREAM)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([W / 2 - 460, 500, W / 2 + 460, 1400], fill=(255, 244, 214, 90))
    bg = Image.alpha_composite(bg, glow.filter(ImageFilter.GaussianBlur(160)))
    particles = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(particles)
    for _ in range(45):
        x, y = random.randint(0, W), random.randint(0, H)
        r = random.uniform(1.2, 2.6)
        pd.ellipse([x - r, y - r, x + r, y + r], fill=(*GOLD_LIGHT[:3], random.randint(30, 80)))
    bg = Image.alpha_composite(bg, particles.filter(ImageFilter.GaussianBlur(0.5)))
    d = ImageDraw.Draw(bg)
    d.line([(90, 120), (990, 120)], fill=(*GOLD[:3], 90), width=2)
    d.line([(90, 1878), (990, 1878)], fill=(*GOLD[:3], 90), width=2)
    bg.save(out_dir / "bg_bright.png")


def build_vignette(out_dir: Path):
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse([-160, -280, W + 160, H + 280], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(180))
    inv = Image.eval(mask, lambda v: 255 - v).point(lambda v: int(v * 0.75))
    vignette = Image.new("RGBA", (W, H), (8, 6, 4, 255))
    vignette.putalpha(inv)
    vignette.save(out_dir / "vignette.png")


def build_flash(out_dir: Path):
    Image.new("RGBA", (W, H), (255, 250, 240, 215)).save(out_dir / "flash_white.png")


def build_ai_tag(out_dir: Path, text="AI 활용 제작 콘텐츠"):
    f = sfont(24, "Medium")
    tw = tracked_width(text, f, 0)
    w, h = int(tw + 40), 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=10, fill=(20, 16, 12, 150))
    d.text((20, 9), text, font=f, fill=(230, 220, 200, 235))
    im.save(out_dir / "ai_tag.png")


def build_logo_xl(out_dir: Path):
    logo = Image.open(LOGO_PATH).convert("RGBA")
    w, h = logo.size
    new_w = 520
    new_h = int(h * new_w / w)
    logo.resize((new_w, new_h), Image.LANCZOS).save(out_dir / "logo_xl.png")


def build_title_block(out_dir: Path, name_text: str, price_text: str):
    title_w, title_h = 900, 190
    title = Image.new("RGBA", (title_w, title_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(title)
    d.rounded_rectangle([60, 10, title_w - 60, title_h - 40], radius=14, outline=GOLD, width=2)
    d.rounded_rectangle([66, 16, title_w - 66, title_h - 46], radius=11, outline=GOLD, width=1)

    # 2026-08-27: 상품명이 길면(20자 넘는 가전제품명 등) 고정 52px로는 좌우 장식 밖으로
    # 삐져나가 잘려 보이는 문제 — 폭에 맞춰 폰트(+트래킹)를 줄이고, 그래도 안 맞으면 말줄임.
    MAX_NAME_W = 660
    size1, min_size1, tracking = 52, 30, 10
    f1 = sfont(size1, "Bold")
    tracked_w = tracked_width(name_text, f1, tracking)
    while tracked_w > MAX_NAME_W and size1 > min_size1:
        size1 -= 2
        tracking = max(4, round(10 * size1 / 52))
        f1 = sfont(size1, "Bold")
        tracked_w = tracked_width(name_text, f1, tracking)
    if tracked_w > MAX_NAME_W:
        original = name_text
        while tracked_width(name_text + "…", f1, tracking) > MAX_NAME_W and len(name_text) > 1:
            name_text = name_text[:-1]
        if name_text != original:
            name_text = name_text.rstrip() + "…"
        tracked_w = tracked_width(name_text, f1, tracking)
    name_x = (title_w - tracked_w) / 2
    name_y = 30

    shadow = Image.new("RGBA", (title_w, title_h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    draw_tracked(sd, (name_x, name_y + 4), name_text, f1, (30, 20, 8, 130), tracking)
    shadow = shadow.filter(ImageFilter.GaussianBlur(4))
    title.alpha_composite(shadow)

    base = Image.new("RGBA", (title_w, title_h), (0, 0, 0, 0))
    bd = ImageDraw.Draw(base)
    draw_tracked(bd, (name_x, name_y), name_text, f1, (96, 66, 24, 255), tracking, stroke_width=3, stroke_fill=(96, 66, 24, 255))
    title.alpha_composite(base)

    mask = Image.new("L", (title_w, title_h), 0)
    md = ImageDraw.Draw(mask)
    draw_tracked(md, (name_x, name_y), name_text, f1, 255, tracking)

    stops = [
        (0.0, (250, 232, 176)),
        (0.35, (214, 168, 92)),
        (0.55, (178, 130, 46)),
        (0.75, (222, 182, 108)),
        (1.0, (168, 124, 58)),
    ]
    arr = np.zeros((title_h, title_w, 3), dtype=np.uint8)
    for y in range(title_h):
        t = y / title_h
        for i in range(len(stops) - 1):
            t0, c0 = stops[i]
            t1, c1 = stops[i + 1]
            if t0 <= t <= t1:
                fr = (t - t0) / (t1 - t0) if t1 > t0 else 0
                arr[y, :, :] = tuple(int(c0[k] + (c1[k] - c0[k]) * fr) for k in range(3))
                break
    grad = Image.fromarray(arr, "RGB").convert("RGBA")
    gradient_text = Image.composite(grad, Image.new("RGBA", (title_w, title_h), (0, 0, 0, 0)), mask)
    title.alpha_composite(gradient_text)

    highlight = Image.new("RGBA", (title_w, title_h), (0, 0, 0, 0))
    hd = ImageDraw.Draw(highlight)
    draw_tracked(hd, (name_x, name_y - 1), name_text, f1, (255, 250, 225, 90), tracking)
    hmask = Image.new("L", (title_w, title_h), 0)
    ImageDraw.Draw(hmask).rectangle([0, 0, title_w, name_y + 20], fill=255)
    highlight = Image.composite(highlight, Image.new("RGBA", (title_w, title_h), (0, 0, 0, 0)), hmask)
    title.alpha_composite(highlight)

    d2 = ImageDraw.Draw(title)
    line_y = name_y + 30
    d2.line([(name_x - 46, line_y), (name_x - 14, line_y)], fill=(*GOLD[:3], 200), width=2)
    d2.line([(name_x + tracked_w + 14, line_y), (name_x + tracked_w + 46, line_y)], fill=(*GOLD[:3], 200), width=2)
    d2.regular_polygon((name_x - 54, line_y, 5), n_sides=4, rotation=45, fill=(*GOLD[:3], 220))
    d2.regular_polygon((name_x + tracked_w + 54, line_y, 5), n_sides=4, rotation=45, fill=(*GOLD[:3], 220))

    f2 = sfont(32, "Medium")
    w2 = tracked_width(price_text, f2, 0)
    d2.text(((title_w - w2) / 2, 106), price_text, font=f2, fill=CHARCOAL)
    d2.regular_polygon((title_w / 2 - w2 / 2 - 24, 122, 6), n_sides=4, rotation=45, fill=GOLD)
    d2.regular_polygon((title_w / 2 + w2 / 2 + 24, 122, 6), n_sides=4, rotation=45, fill=GOLD)

    title.save(out_dir / "title_block.png")


def build_glass_card(out_dir: Path, idx: int, label: str, value: str):
    icon_key = ICON_ORDER[(idx - 1) % len(ICON_ORDER)]
    card_w, card_h, r = 800, 210, 22
    pad = 40
    canvas = Image.new("RGBA", (card_w + pad * 2, card_h + pad * 2), (0, 0, 0, 0))

    # 2026-09-18 버그 수정: 그림자를 카드와 같은 크기로 그려서 (pad, pad+10) 위치에
    # 붙였는데, 계산상 여백(40px)이 넉넉해 보였지만 GaussianBlur(18)의 실제 번짐
    # 폭이 그보다 커서 캔버스 경계에서 그대로 잘렸다 — 그 결과 카드 모서리 밖으로
    # 그림자가 각지게 삐져나온 것처럼 보였음(사용자가 실제 발행 영상 캡처로 확인).
    # 카드보다 확실히 작게(inset) 그림자를 그려서, 블러가 얼마나 퍼지든 캔버스
    # 경계에 닿기 전에 항상 자연스럽게 옅어지도록 여유를 크게 잡음.
    shadow_inset = 26
    shadow_w, shadow_h = card_w - shadow_inset * 2, card_h - shadow_inset * 2
    shadow = Image.new("RGBA", (shadow_w, shadow_h), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        [0, 0, shadow_w - 1, shadow_h - 1], radius=max(4, r - shadow_inset // 2), fill=(30, 22, 12, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    canvas.alpha_composite(shadow, (pad + shadow_inset, pad + shadow_inset + 10))

    # 2026-09-18 버그 수정: 패널이 반투명(150/255)이라 바로 밑에 깔린 그림자(어두운
    # 색)가 패널 전체에 걸쳐 비쳐 보였다 — 카드 가장자리에만 은은하게 보여야 할
    # 그림자가 카드 안쪽 대부분(특히 텍스트 아래쪽)까지 어둡게 물들이고 있었음
    # (사용자 지적: "스펙 카드는 왜이래.. 배경처리 잘해봐"). 패널을 훨씬 불투명하게
    # 올려서 그림자는 카드 바깥 가장자리에서만 살짝 비치고 안쪽은 깨끗하게 보이게 함.
    panel = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
    ImageDraw.Draw(panel).rounded_rectangle([0, 0, card_w - 1, card_h - 1], radius=r, fill=(255, 251, 244, 240))
    canvas.alpha_composite(panel, (pad, pad))

    # 2026-09-18 버그 수정: 카드 안쪽에 사각형 회색 얼룩이 보이던 원인 — 이 "사각형
    # 유리광택" 레이어도 배경을 (0,0,0,0)(검정+투명)으로 채운 뒤 흰색을 블러링해서,
    # 카드 내부(마스크로 잘리기 전)에서 흰색-검정 경계가 회색 얼룩으로 번졌었음
    # (골드링과 동일한 원인, 사용자 지적: "스펙 카드는 왜이래.. 배경처리 잘해봐").
    # 배경을 흰색+알파0으로 채워서 블러 경계에서도 색이 계속 흰 톤을 유지하게 함.
    sheen = Image.new("RGBA", (card_w, card_h), (255, 255, 255, 0))
    ImageDraw.Draw(sheen).rounded_rectangle([0, 0, card_w - 1, int(card_h * 0.5)], radius=r, fill=(255, 255, 255, 55))
    sheen = sheen.filter(ImageFilter.GaussianBlur(10))
    sheen_mask = Image.new("L", (card_w, card_h), 0)
    ImageDraw.Draw(sheen_mask).rounded_rectangle([0, 0, card_w - 1, card_h - 1], radius=r, fill=255)
    canvas.alpha_composite(Image.composite(sheen, Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0)), sheen_mask), (pad, pad))

    border = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
    ImageDraw.Draw(border).rounded_rectangle([0, 0, card_w - 1, card_h - 1], radius=r, outline=(*GOLD[:3], 210), width=2)
    canvas.alpha_composite(border, (pad, pad))

    icon = ICONS[icon_key](size=72)
    canvas.alpha_composite(icon, (pad + 20, pad + int(card_h / 2 - 36)))
    dd = ImageDraw.Draw(canvas)
    dd.text((pad + 108, pad + 30), label, font=sfont(34, "SemiBold"), fill=GOLD_DEEP)
    dd.text((pad + 108, pad + 98), value, font=sfont(40, "Regular"), fill=CHARCOAL)
    canvas.save(out_dir / f"gold_card{idx}.png")


def build_step_badge(out_dir: Path, n: int, size=176):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([8, 8, size - 8, size - 8], outline=GOLD, width=4)
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(5)))
    d.ellipse([8, 8, size - 8, size - 8], fill=(20, 16, 12, 235), outline=GOLD, width=4)
    d.ellipse([16, 16, size - 16, size - 16], outline=GOLD, width=1)
    f = sfont(78, "SemiBold")
    text = f"{n:02d}"
    tw = d.textlength(text, font=f)
    d.text(((size - tw) / 2, size / 2 - 54), text, font=f, fill=GOLD_LIGHT)
    im.save(out_dir / f"step_badge{n}.png")


def _wrap_lines(text, font, draw, max_w):
    words = text.split()  # 줄바꿈도 공백으로 취급(textlength는 줄바꿈이 있으면 예외)
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def build_caption(out_dir: Path, name: str, text: str, max_width=920, font_size=38, min_font_size=24, max_lines=2):
    """자막은 최대 2줄까지만 허용 (2026-08-27, 처음엔 항상 1줄로 강제했다가 — 긴 문장에서
    글자가 너무 작아진다는 피드백으로 2줄까지 허용하고, 그래도 안 맞으면 폰트를 줄임)."""
    # 2026-12-23: Gemini 문장에 줄바꿈이 섞이면 textlength가 "can't measure length of
    # multiline text"로 죽는다(명리마스터 롱폼 미발행) -> 공백으로 정리.
    text = " ".join(text.split())
    tmp = Image.new("RGBA", (10, 10))
    d0 = ImageDraw.Draw(tmp)
    inner_w = max_width - 60
    size = font_size
    f = sfont(size, "SemiBold")
    lines = _wrap_lines(text, f, d0, inner_w)
    while len(lines) > max_lines and size > min_font_size:
        size -= 2
        f = sfont(size, "SemiBold")
        lines = _wrap_lines(text, f, d0, inner_w)
    if len(lines) > max_lines:
        lines = lines[: max_lines - 1] + [" ".join(lines[max_lines - 1 :])]

    line_h = int(size * 1.3)
    line_gap = 6
    pad = 20
    h = line_h * len(lines) + line_gap * (len(lines) - 1) + pad * 2
    w = max_width
    pill = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(pill)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=18, fill=(18, 14, 10, 175))
    d.rounded_rectangle([0, 0, w - 1, 2], radius=0, fill=(*GOLD_LIGHT[:3], 200))
    for i, line in enumerate(lines):
        lw = d0.textlength(line, font=f)
        y = pad + i * (line_h + line_gap)
        d.text(((w - lw) / 2, y), line, font=f, fill=(250, 246, 238, 255))
    pill.save(out_dir / f"caption_{name}.png")


def build_rank_badge(out_dir: Path, rank: int):
    """부업실험실 링크 페이지에서 이 상품이 몇 번째 카드인지 보여주는 배지 (2026-09-10,
    사용자 요청: 나중에 링크 페이지에서 번호로 검색해 찾을 수 있게 화면에도 노출).
    로고(LOGO_XY, 좌상단)와 대칭되는 우상단 빈 공간에 배치 — 스펙 순서를 나타내는
    step_badge(01/02/03, BADGE_XY=(720,400))와는 자리도 의미도 다르므로 헷갈리지 않게
    스타일(원형 대신 알약형 태그)도 다르게 잡음."""
    # 2026-09-10: 처음엔 AI고지 태그 정도 크기로 만들었는데 사용자 피드백("눈에 띄게
    # 해야지") — 폰트/패딩을 확 키우고(가격 텍스트급), assemble_video.py에서 CTA버튼과
    # 같은 방식(사인파 스케일 펄스)으로 미세하게 맥동시켜 시선을 끌게 함.
    f_label = sfont(28, "SemiBold")
    f_num = sfont(48, "Bold")
    label_text = "검색번호"
    num_text = f"No.{rank}"
    tw_label = tracked_width(label_text, f_label, 1)
    tw_num = tracked_width(num_text, f_num, 1)
    w = int(max(tw_label, tw_num) + 80)
    h = 138
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle([4, 4, w - 5, h - 5], radius=22, fill=(255, 214, 140, 130))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(10)))
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=20, fill=(20, 16, 12, 210), outline=GOLD_LIGHT, width=3)
    dl = ImageDraw.Draw(im)
    draw_tracked(dl, ((w - tw_label) / 2, 16), label_text, f_label, (235, 224, 200, 240), 1)
    dtxt = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dtxt)
    draw_tracked(dd, ((w - tw_num) / 2, 62), num_text, f_num, GOLD_LIGHT, 1, stroke_width=1, stroke_fill=GOLD_LIGHT)
    im.alpha_composite(dtxt)
    im.save(out_dir / "rank_badge.png")


def build_cta_button(out_dir: Path, text="지금 링크 확인 ▶"):
    w, h = 560, 108
    btn = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(btn)
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle([8, 8, w - 8, h - 8], radius=(h - 16) // 2, fill=(255, 214, 140, 120))
    btn.alpha_composite(glow.filter(ImageFilter.GaussianBlur(10)))
    d.rounded_rectangle([8, 8, w - 8, h - 8], radius=(h - 16) // 2, fill=(214, 168, 92, 255), outline=(255, 240, 210, 255), width=2)
    f = sfont(38, "SemiBold")
    tw = d.textlength(text, font=f)
    d.text(((w - tw) / 2, (h - 46) / 2), text, font=f, fill=(35, 26, 14, 255))
    btn.save(out_dir / "cta_button.png")


def build_product_assets(out_dir: Path, product_image_path: Path, frame_w=600):
    prod = Image.open(product_image_path).convert("RGBA")
    frame_h = frame_w
    radius, border = int(frame_w * 0.047), 5
    pw, ph = prod.size
    scale = max(frame_w / pw, frame_h / ph)
    nw, nh = int(pw * scale), int(ph * scale)
    prod_r = prod.resize((nw, nh), Image.LANCZOS)
    left, top = (nw - frame_w) // 2, (nh - frame_h) // 2
    prod_c = prod_r.crop((left, top, left + frame_w, top + frame_h))
    mask = Image.new("L", (frame_w, frame_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, frame_w - 1, frame_h - 1], radius=radius, fill=255)
    framed = Image.new("RGBA", (frame_w, frame_h), (0, 0, 0, 0))
    framed.paste(prod_c, (0, 0), mask)

    pad = int(frame_w * 0.05)
    canvas = Image.new("RGBA", (frame_w + pad * 2, frame_h + pad * 2), (0, 0, 0, 0))
    ring = Image.new("RGBA", (frame_w, frame_h), (0, 0, 0, 0))
    ImageDraw.Draw(ring).rounded_rectangle([0, 0, frame_w - 1, frame_h - 1], radius=radius, outline=GOLD, width=border)
    canvas.alpha_composite(ring.filter(ImageFilter.GaussianBlur(6)), (pad, pad))
    canvas.alpha_composite(framed, (pad, pad))
    ImageDraw.Draw(canvas).rounded_rectangle([pad, pad, pad + frame_w - 1, pad + frame_h - 1], radius=radius, outline=GOLD, width=border)
    canvas.save(out_dir / "product_framed.png")

    fw, fh = canvas.size
    shadow_canvas = Image.new("RGBA", (fw + 70, 120), (0, 0, 0, 0))
    ImageDraw.Draw(shadow_canvas).ellipse([45, 12, fw + 25, 100], fill=(20, 14, 8, 150))
    shadow_canvas = shadow_canvas.filter(ImageFilter.GaussianBlur(22))
    shadow_canvas.save(out_dir / "product_shadow.png")

    # 2026-08-27: 카드와 간격이 좁아서(10px) 리플렉션의 둥근 모서리가 마치 카드
    # 조각이 튀어나온 것처럼 보인다는 피드백 — 훨씬 짧고 옅게, 가우시안 블러로
    # 윤곽선 자체를 흐려서 "형태가 있는 조각"이 아니라 은은한 광택 정도로만 보이게 함.
    refl_h = max(20, int(fh * 0.035))
    reflection = ImageOps.flip(canvas).convert("RGBA").crop((0, 0, fw, refl_h))
    grad = Image.new("L", (fw, refl_h), 0)
    gd = ImageDraw.Draw(grad)
    for y in range(refl_h):
        gd.line([(0, y), (fw, y)], fill=int(40 * (1 - y / refl_h)))
    r, g, b, a0 = reflection.split()
    a_arr = (np.asarray(a0).astype(float) * (np.asarray(grad).astype(float) / 255.0)).astype("uint8")
    reflection.putalpha(Image.fromarray(a_arr, mode="L"))
    reflection = reflection.filter(ImageFilter.GaussianBlur(4))
    reflection.save(out_dir / "product_reflection.png")

    return canvas.size


def build_product_video_assets(out_dir: Path, frame_w=600):
    """상품 AI영상(Seedance) 합성용 라운드마스크+골드링+배경패치 (2026-09-11 도입).
    build_product_assets()의 정지이미지 링 스타일과 동일하게 맞춰서, AI영상이 성공하든
    실패해서 정지이미지로 폴백하든 같은 액자처럼 보이게 한다. product.jpg가 아직 없어도
    (다운로드 전이어도) bg_bright.png만 있으면 만들 수 있어서 build_all() 앞쪽에서
    항상 생성 — AI영상 생성 성공 여부와 무관하게 미리 준비해두는 저비용 자산이라
    조건부로 만들 필요가 없음.
    """
    radius, border = int(frame_w * 0.047), 5
    pad = int(frame_w * 0.05)

    mask = Image.new("L", (frame_w, frame_w), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, frame_w - 1, frame_w - 1], radius=radius, fill=255)
    mask.save(out_dir / "round_mask.png")

    canvas = Image.new("RGBA", (frame_w + pad * 2, frame_w + pad * 2), (0, 0, 0, 0))
    # 2026-09-18 버그 수정: 링 바깥으로 어두운 얼룩이 삐져나오는 두 번째 문제(사용자가
    # 배경 마스크 수정 후에도 "여전히 배경 삐져나온다"고 재확인) — PIL의 GaussianBlur는
    # 미리 알파를 곱하지(premultiply) 않고 블러링해서, 투명(0,0,0,0) 영역의 검은색이
    # 반투명 가장자리로 섞여 들어가 골드 대신 거뭇한 얼�룩으로 번짐. 배경을 (0,0,0,0)
    # 대신 GOLD 색+알파0으로 채워서, 블러로 알파가 옅어지는 가장자리에서도 색상은
    # 계속 골드 톤을 유지하게 함(검은 얼룩 방지).
    ring = Image.new("RGBA", (frame_w, frame_w), (*GOLD[:3], 0))
    ImageDraw.Draw(ring).rounded_rectangle([0, 0, frame_w - 1, frame_w - 1], radius=radius, outline=GOLD, width=border)
    canvas.alpha_composite(ring.filter(ImageFilter.GaussianBlur(6)), (pad, pad))
    ImageDraw.Draw(canvas).rounded_rectangle([pad, pad, pad + frame_w - 1, pad + frame_w - 1], radius=radius, outline=GOLD, width=border)
    canvas.save(out_dir / "product_ring.png")

    # assemble_video.PRODUCT_XY(210,470)와 반드시 일치해야 함 — 실제 그 위치에 깔릴
    # 배경(bg_bright.png의 방사형 글로우 그라데이션)을 그대로 잘라써서, AI영상의 투명
    # 모서리 밑에 놓았을 때 이음매 없이 붙게 함.
    product_x, product_y = 210, 470
    canvas_size = frame_w + pad * 2
    bg = Image.open(out_dir / "bg_bright.png").convert("RGB")
    patch = bg.crop((product_x, product_y, product_x + canvas_size, product_y + canvas_size))
    # 2026-09-18 버그 수정: patch가 사각형 그대로라 라운드+골드링(round_mask/ring)과
    # 합성했을 때 네 모서리에서 사각형 배경이 골드링 바깥으로 삐져나와 보였다
    # (사용자가 실제 발행 영상 캡처로 확인, No.51 상품컷). round_mask.png와 정확히
    # 같은 위치(pad, pad)·같은 반경으로 알파를 씌워, 라운드 영역 밖은 투명하게
    # 만든다 — 그 영역은 합성 시 이미 같은 배경이 밑에 깔려 있어(assemble_video.py가
    # bg_bright.png를 base로 쓰고 그 위에 이 patch를 올림) 투명해도 이음매가 안 생긴다.
    patch = patch.convert("RGBA")
    round_alpha = Image.new("L", (canvas_size, canvas_size), 0)
    round_alpha.paste(mask, (pad, pad))
    patch.putalpha(round_alpha)
    patch.save(out_dir / "product_video_backdrop.png")


def build_all(out_dir: Path, product_name: str, price: str, product_image_path: Path,
              spec1, spec2, spec3, hook_speech: str, cta_speech: str,
              cta_text: str = "지금 링크 확인 ▶", rank: int | None = None):
    out_dir.mkdir(parents=True, exist_ok=True)
    build_bg(out_dir)
    build_product_video_assets(out_dir)
    build_vignette(out_dir)
    build_flash(out_dir)
    build_ai_tag(out_dir)
    build_logo_xl(out_dir)
    build_title_block(out_dir, product_name, price)
    # 2026-09-10: rank가 없으면(링크 페이지 업데이트 실패) 배지 자체를 생성하지 않음 —
    # assemble_video.py가 이 파일 존재 여부로 배지 오버레이를 건너뛰므로 존재하지도
    # 않는 번호를 화면에 보여주는 사고를 원천 차단.
    if rank is not None:
        build_rank_badge(out_dir, rank)
    canvas_size = build_product_assets(out_dir, product_image_path)
    for i, (label, value) in enumerate((spec1, spec2, spec3), start=1):
        build_glass_card(out_dir, i, label, value)
        build_step_badge(out_dir, i)
    # 2026-08-27: 설명구간 자막(caption_beat) 제거 — 카드에 이미 같은 문구가 적혀있어 중복이고,
    # 자막 위치가 유튜브 쇼츠 렌즈 배너와 겹치는 문제도 있었음(assemble_video.py 참고).
    build_caption(out_dir, "hook", hook_speech)
    build_caption(out_dir, "cta", cta_speech)
    build_cta_button(out_dir, cta_text)
    print(f"[build_graphics] 전체 그래픽 생성 완료: {out_dir} (product canvas {canvas_size})")
    return canvas_size
