#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
03_end_card.py
==============
بيولّد كارت النهاية (End Card) اللي بيظهر آخر الفيديو: صورة واحدة 1080x1920.
الكارت ده هو اللي بيحوّل المشاهد لمتابع، فخليه بسيط وواضح.

التسطيب:
  pip install pillow

الاستخدام:
  python3 Visuals/03_end_card.py --out output/endcard.png
  python3 Visuals/03_end_card.py --out output/endcard.png --title "شكراً على المشاهدة" \
      --subtitle "فيديو جديد كل أسبوع" --cta "تابعني" --logo logo.png --bg background.jpg

  python3 Visuals/03_end_card.py --out out.png --bg photo.jpg --darken 0.55

لو حطيت --bg، بيقص الصورة تغطية كاملة ويعتّمها شوية عشان الكلام يبان.
"""

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/GeezaPro.ttc",
    "C:/Windows/Fonts/arialbd.ttf",
]


def find_font(user_font=None):
    if user_font:
        if not Path(user_font).exists():
            sys.exit("[خطأ] الخط مش موجود: %s" % user_font)
        return user_font
    for p in FONT_CANDIDATES:
        if Path(p).exists():
            return p
    return None


def rtl_kwargs():
    try:
        from PIL import features
        if features.check("raqm"):
            return {"direction": "rtl", "language": "ar"}
    except Exception:
        pass
    return {}


def text_rtl(draw, xy, text, font, fill, anchor="mm"):
    kwargs = rtl_kwargs()
    if not kwargs:
        try:
            import arabic_reshaper
            from bidi.algorithm import get_display
            text = get_display(arabic_reshaper.reshape(text))
        except ImportError:
            pass
    draw.text(xy, text, font=font, fill=fill, anchor=anchor, **kwargs)


def cover(img, size):
    """يقص الصورة بحيث تملأ المقاس من غير تشويه."""
    W, H = size
    iw, ih = img.size
    scale = max(W / iw, H / ih)
    img = img.resize((max(1, int(iw * scale)), max(1, int(ih * scale))), Image.LANCZOS)
    iw, ih = img.size
    left = (iw - W) // 2
    top = (ih - H) // 2
    return img.crop((left, top, left + W, top + H))


def wrap(text, font, max_width, draw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def main():
    ap = argparse.ArgumentParser(description="توليد كارت نهاية عمودي للفيديو.")
    ap.add_argument("--out", default="output/endcard.png", help="ملف الصورة الناتجة")
    ap.add_argument("--title", default="شكراً على المشاهدة", help="العنوان الكبير")
    ap.add_argument("--subtitle", default="فيديو جديد كل أسبوع", help="سطر تحت العنوان")
    ap.add_argument("--cta", default="تابعني عشان يوصلك الجديد", help="نص الزر")
    ap.add_argument("--logo", default=None, help="صورة لوجو شفافة (اختياري)")
    ap.add_argument("--bg", default=None, help="صورة خلفية (اختياري)")
    ap.add_argument("--darken", type=float, default=0.5, help="تعتيم الخلفية 0 لـ 1")
    ap.add_argument("--accent", default="#FFB020", help="لون الزر")
    ap.add_argument("--size", default="1080x1920", help="المقاس")
    ap.add_argument("--font", default=None, help="مسار خط عربي")
    args = ap.parse_args()

    try:
        W, H = [int(x) for x in args.size.lower().split("x")]
    except ValueError:
        sys.exit("[خطأ] --size لازم يكون بالشكل 1080x1920")

    accent = args.accent.lstrip("#")
    accent_rgb = tuple(int(accent[i:i + 2], 16) for i in (0, 2, 4))

    # --- الخلفية ---
    if args.bg:
        if not Path(args.bg).exists():
            sys.exit("[خطأ] صورة الخلفية مش موجودة: %s" % args.bg)
        img = cover(Image.open(args.bg).convert("RGB"), (W, H))
        overlay = Image.new("RGB", (W, H), (0, 0, 0))
        img = Image.blend(img, overlay, max(0.0, min(1.0, args.darken)))
    else:
        img = Image.new("RGB", (W, H), (12, 13, 20))
        # لمعة خفيفة في النص
        glow = Image.new("L", (W, H), 0)
        gd = ImageDraw.Draw(glow)
        gd.ellipse([W // 2 - 420, H // 2 - 620, W // 2 + 420, H // 2 + 260], fill=70)
        glow = glow.filter(ImageFilter.GaussianBlur(140))
        img = Image.composite(Image.new("RGB", (W, H), (34, 30, 60)), img, glow)

    draw = ImageDraw.Draw(img)

    font_path = find_font(args.font)
    if not font_path:
        sys.exit("[خطأ] مفيش خط عربي. حدد --font بمسار خط .ttf")

    f_title = ImageFont.truetype(font_path, int(H * 0.055))
    f_sub = ImageFont.truetype(font_path, int(H * 0.026))
    f_cta = ImageFont.truetype(font_path, int(H * 0.028))

    cx = W // 2
    cy = int(H * 0.42)

    # --- اللوجو (لو موجود) ---
    if args.logo:
        if not Path(args.logo).exists():
            sys.exit("[خطأ] اللوجو مش موجود: %s" % args.logo)
        logo = Image.open(args.logo).convert("RGBA")
        target_w = int(W * 0.28)
        ratio = target_w / logo.width
        logo = logo.resize((target_w, int(logo.height * ratio)), Image.LANCZOS)
        img.paste(logo, (cx - logo.width // 2, cy - int(H * 0.20)), logo)

    # --- العنوان ---
    y = cy
    for line in wrap(args.title, f_title, int(W * 0.82), draw):
        text_rtl(draw, (cx, y), line, f_title, (255, 255, 255))
        y += int(H * 0.072)

    # --- السطر اللي تحته ---
    y += int(H * 0.01)
    for line in wrap(args.subtitle, f_sub, int(W * 0.78), draw):
        text_rtl(draw, (cx, y), line, f_sub, (208, 212, 224))
        y += int(H * 0.038)

    # --- الزر ---
    y += int(H * 0.05)
    bbox = draw.textbbox((0, 0), args.cta, font=f_cta)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    pad_x, pad_y = int(W * 0.06), int(H * 0.018)
    btn_w, btn_h = tw + pad_x * 2, th + pad_y * 2
    x0, y0 = cx - btn_w // 2, y - btn_h // 2
    draw.rounded_rectangle([x0, y0, x0 + btn_w, y0 + btn_h], radius=btn_h // 2, fill=accent_rgb)
    text_rtl(draw, (cx, y), args.cta, f_cta, (20, 18, 12))

    # --- شريط سفلي صغير ---
    draw.rectangle([0, H - 14, W, H], fill=accent_rgb)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "PNG")
    print("[تمام] كارت النهاية: %s (%dx%d)" % (out, W, H))
    print("\nالخطوة اللي بعدها:")
    print("  bash Video_Automation/01_audio_images_to_video.sh --audio output/voice.wav "
          "--images output/slides --endcard %s" % out)


if __name__ == "__main__":
    main()
