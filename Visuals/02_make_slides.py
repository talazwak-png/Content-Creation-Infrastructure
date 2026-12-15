#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
02_make_slides.py
=================
بيولّد صور سلايدات عمودية (1080x1920) من ملف نص، جاهزة تدخل على المونتاج.
مفيد لما ميكونش عندك صور، أو عايز سلايدات نصوص نضيفة زي القنوات التعليمية.

بيستخدم Pillow بس. مفيش أي موديل ذكاء اصطناعي، فبيشتغل في ثانية.

التسطيب (مرة واحدة):
  pip install pillow

الاستخدام:
  python3 Visuals/02_make_slides.py --text Scripts/examples/slides_example.txt --outdir output/slides

شكل ملف النص: كل سلايد بينها وبين اللي بعدها سطر فيه ---
  أول سلايد
  ---
  تاني سلايد
  ---
  تالت سلايد

خيارات:
  --size 1080x1920      مقاس الصورة
  --style dark|light    لون الخلفية
  --accent "#FFB020"    لون الخط الجانبي
  --font /path/font.ttf خط عربي (لو سيبته فاضي بيدوّر على خط عربي في النظام)
  --index               يحط رقم السلايد فوق (1/7)
"""

import argparse
import os
import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# خطوط بندوّر عليها. الأولوية لخطوط عربي، وفي الآخر خط فيه كل الرموز
# (عشان لو النص فيه حروف إنجليزي أو رموز زي = / % ميتحوّلش لمربعات فاضية).
FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf",
    "/usr/share/fonts/truetype/amiri/Amiri-Bold.ttf",
    "/System/Library/Fonts/Supplemental/GeezaPro.ttc",          # ماك
    "C:/Windows/Fonts/arialbd.ttf",                             # ويندوز
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",     # شبكة أمان: فيه عربي ورموز
]

# خط بيتعرف عليه الحروف اللاتينية والأرقام (لكتابة أرقام السلايد)
LATIN_FONTS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]

_TOFU_CACHE = {}


def _glyph_ok(font, ch):
    """بيكشف لو الحرف مش موجود في الخط (بيطلع مربع فاضي)."""
    if ch.isspace():
        return True
    key = (id(font), ch)
    if key in _TOFU_CACHE:
        return _TOFU_CACHE[key]
    ref = font.getmask("\ue000")          # حرف خاص مش موجود في أي خط
    m = font.getmask(ch)
    ok = not (bytes(m) == bytes(ref) and m.size == ref.size)
    _TOFU_CACHE[key] = ok
    return ok


def coverage(font_path, text, size=40):
    """نسبة الحروف اللي الخط ده يقدر يكتبها من النص."""
    try:
        font = ImageFont.truetype(font_path, size)
    except Exception:
        return 0.0
    chars = set(ch for ch in text if not ch.isspace())
    if not chars:
        return 1.0
    good = sum(1 for ch in chars if _glyph_ok(font, ch))
    return good / len(chars)


def pick_font(text, user_font=None):
    """
    بيختار أحسن خط للنص ده بالتحديد.
    نص عربي خالص -> خط عربي جميل. نص فيه رموز/إنجليزي -> خط يغطي كل حاجة.
    """
    if user_font:
        if not Path(user_font).exists():
            sys.exit("[خطأ] الخط مش موجود: %s" % user_font)
        cov = coverage(user_font, text)
        if cov < 1.0:
            missing = sorted(set(ch for ch in text
                                 if not ch.isspace() and not _glyph_ok(ImageFont.truetype(user_font, 40), ch)))
            print("[تحذير] الخط اللي اخترته مش فيه الرموز دي: %s" % " ".join(missing))
        return user_font

    best, best_cov = None, -1.0
    for cand in FONT_CANDIDATES:
        if not Path(cand).exists():
            continue
        cov = coverage(cand, text)
        if cov > best_cov:
            best, best_cov = cand, cov
    if best is None:
        return None
    if best_cov < 1.0:
        font = ImageFont.truetype(best, 40)
        missing = sorted(set(ch for ch in text if not ch.isspace() and not _glyph_ok(font, ch)))
        print("[تحذير] الرموز دي مش موجودة في أي خط عندك: %s" % " ".join(missing))
        print("        لو عايز تظهر، نزّل خط Cairo أو IBM Plex Sans Arabic (مجانيين) وحطهم بـ --font")
    return best


def has_rtl_support():
    """Pillow بيشكّل العربي صح لو اتبنى مع Raqm. لو مش موجود، العربي بيطلع مقطّع."""
    try:
        from PIL import features
        return bool(features.check("raqm"))
    except Exception:
        return False


def draw_text_rtl(draw, xy, text, font, fill, anchor="mm", align="center"):
    """
    بيكتب نص عربي صح. لو Raqm مش موجود بيحاول يستخدم arabic_reshaper + bidi،
    ولو الاتنين مش موجودين بيكتبه زي ما هو ويطلّع تحذير.
    """
    kwargs = {}
    if has_rtl_support():
        kwargs = {"direction": "rtl", "language": "ar"}
    else:
        try:
            import arabic_reshaper
            from bidi.algorithm import get_display
            text = get_display(arabic_reshaper.reshape(text))
        except ImportError:
            print("[تحذير] مكتبة Raqm مش موجودة، والعربي ممكن يطلع مقطّع. "
                  "ثبّت: pip install arabic-reshaper python-bidi")
    draw.text(xy, text, font=font, fill=fill, anchor=anchor, align=align, **kwargs)


def wrap_arabic(text, font, max_width, draw):
    """تقسيم النص لسطور بحيث ميتعديش عرض معين."""
    words = text.split()
    lines, current = [], ""
    for w in words:
        trial = (current + " " + w).strip()
        width = draw.textlength(trial, font=font)
        if width <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = w
    if current:
        lines.append(current)
    return lines


def make_gradient(size, top_color, bottom_color):
    """خلفية متدرجة بسيطة من فوق لتحت."""
    w, h = size
    base = Image.new("RGB", (1, h))
    px = base.load()
    for y in range(h):
        t = y / max(1, h - 1)
        px[0, y] = tuple(int(top_color[i] + (bottom_color[i] - top_color[i]) * t) for i in range(3))
    return base.resize((w, h), Image.BILINEAR)


def build_slide(text, size, style, accent, font_path, index=None, total=None):
    W, H = size
    if style == "light":
        bg = make_gradient((W, H), (250, 250, 248), (228, 232, 238))
        fg = (20, 22, 28)
        sub_fg = (90, 96, 108)
    else:
        bg = make_gradient((W, H), (18, 20, 28), (8, 9, 14))
        fg = (245, 246, 250)
        sub_fg = (150, 156, 170)

    img = bg.copy()
    draw = ImageDraw.Draw(img)

    # شريط لون على الشمال (إحساس هوية بصرية)
    draw.rectangle([0, 0, 18, H], fill=accent)

    title_size = int(H * 0.062)
    font = ImageFont.truetype(font_path, title_size) if font_path else ImageFont.load_default()
    latin = next((p for p in LATIN_FONTS if Path(p).exists()), font_path)
    small = ImageFont.truetype(latin, int(H * 0.024)) if latin else ImageFont.load_default()

    max_width = int(W * 0.78)
    lines = wrap_arabic(text, font, max_width, draw)
    line_h = int(title_size * 1.45)
    block_h = line_h * len(lines)
    y = (H - block_h) // 2

    for line in lines:
        draw_text_rtl(draw, (W // 2, y + line_h // 2), line, font, fg)
        y += line_h

    if index and total:
        # الأرقام والشرطة المائلة بتترسم باتجاه لاتيني عشان "3 / 6" تظهر صح
        draw.text((W // 2, int(H * 0.10)), "%d / %d" % (index, total),
                  font=small, fill=sub_fg, anchor="mm")

    return img


def main():
    ap = argparse.ArgumentParser(description="توليد سلايدات عمودية من نص.")
    ap.add_argument("--text", required=True, help="ملف النص (سلايدات مفصولة بـ ---)")
    ap.add_argument("--outdir", default="output/slides", help="فولدر الصور")
    ap.add_argument("--size", default="1080x1920", help="المقاس، افتراضي 1080x1920")
    ap.add_argument("--style", default="dark", choices=["dark", "light"], help="لون الخلفية")
    ap.add_argument("--accent", default="#FFB020", help="لون الشريط الجانبي")
    ap.add_argument("--font", default=None, help="مسار خط عربي .ttf")
    ap.add_argument("--index", action="store_true", help="يحط رقم السلايد")
    args = ap.parse_args()

    src = Path(args.text)
    if not src.exists():
        sys.exit("[خطأ] ملف النص مش موجود: %s" % src)

    try:
        W, H = [int(x) for x in args.size.lower().split("x")]
    except ValueError:
        sys.exit("[خطأ] --size لازم يكون بالشكل 1080x1920")

    accent = args.accent.lstrip("#")
    accent_rgb = tuple(int(accent[i:i + 2], 16) for i in (0, 2, 4))

    # تقسيم النص لسلايدات
    raw = src.read_text(encoding="utf-8")
    slides = [s.strip() for s in raw.split("---") if s.strip()]
    if not slides:
        sys.exit("[خطأ] ملف النص فاضي")

    all_text = " ".join(slides)
    font_path = pick_font(all_text, args.font)
    if not font_path:
        print("[تحذير] مفيش خط عربي لقيتُه. نزّل Noto Naskh Arabic وحط مساره في --font")
    if font_path and not has_rtl_support():
        print("[ملاحظة] Raqm مش موجود، هستخدم arabic-reshaper لو متسطّب.")

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    for i, text in enumerate(slides, 1):
        img = build_slide(text.replace("\n", " "), (W, H), args.style, accent_rgb,
                          font_path, i if args.index else None, len(slides))
        out = outdir / ("slide_%02d.png" % i)
        img.save(out, "PNG")
        print("[%d/%d] %s" % (i, len(slides), out))

    print("\n[تمام] %d سلايد في: %s" % (len(slides), outdir))
    print("الخطوة اللي بعدها:")
    print("  bash Video_Automation/01_audio_images_to_video.sh --audio output/voice.wav --images %s" % outdir)


if __name__ == "__main__":
    main()
