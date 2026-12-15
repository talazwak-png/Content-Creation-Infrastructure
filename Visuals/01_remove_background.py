#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
01_remove_background.py
=======================
بيشيل خلفية الصورة ويسيب العنصر على خلفية شفافة (PNG). أوفلاين 100%.

بيستخدم rembg (MIT) اللي بيشتغل على موديل U^2-Net. أول تشغيل بينزّل الموديل
(حوالي 170 ميجا) مرة واحدة بس، وبعدها كل حاجة محليّة.

التسطيب:
  pip install rembg onnxruntime pillow

الاستخدام:
  python3 Visuals/01_remove_background.py --image photo.jpg
  python3 Visuals/01_remove_background.py --image photos/            # فولدر كامل
  python3 Visuals/01_remove_background.py --image photo.jpg --bg "#FFFFFF"   # خلفية بيضا
  python3 Visuals/01_remove_background.py --image photo.jpg --bg blur        # خلفية ضبابية من الصورة نفسها

ليه ده مهم؟ عشان تحط الشخصية/المنتج على خلفية تانية في المونتاج من غير هالة.
"""

import argparse
import sys
from pathlib import Path

IMG_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}


def parse_bg(value):
    """--bg ممكن يكون لون (#RRGGBB) أو 'blur' أو 'transparent'."""
    if value in ("transparent", "none", ""):
        return None, "transparent"
    if value == "blur":
        return None, "blur"
    v = value.lstrip("#")
    if len(v) == 6:
        try:
            return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)), "color"
        except ValueError:
            pass
    sys.exit("[خطأ] --bg لازم يكون لون زي #FFFFFF أو 'blur' أو 'transparent'")


def main():
    ap = argparse.ArgumentParser(description="إزالة خلفية الصور أوفلاين.")
    ap.add_argument("--image", required=True, help="ملف صورة أو فولدر")
    ap.add_argument("--outdir", default="output/nobg", help="فولدر الحفظ")
    ap.add_argument("--bg", default="transparent",
                    help="خلفية النتيجة: transparent (افتراضي) أو لون #FFFFFF أو blur")
    ap.add_argument("--model", default="u2net",
                    help="u2net | u2netp (أخف) | isnet-general-use (أدق للبشر)")
    ap.add_argument("--alpha-matting", action="store_true",
                    help="حواف أدق للشعر، بس أبطأ")
    args = ap.parse_args()

    try:
        from rembg import remove, new_session
    except ImportError:
        sys.exit("[خطأ] rembg مش متسطّب.\n  ثبّته بـ: pip install rembg onnxruntime")

    src = Path(args.image)
    if src.is_dir():
        files = sorted(f for f in src.rglob("*") if f.suffix.lower() in IMG_EXTS)
        if not files:
            sys.exit("[خطأ] مفيش صور في الفولدر: %s" % src)
    elif src.exists():
        files = [src]
    else:
        sys.exit("[خطأ] الصورة مش موجودة: %s" % src)

    bg_color, bg_mode = parse_bg(args.bg)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    print("[1/2] بحمّل موديل %s (أول مرة بس بينزل) ..." % args.model)
    session = new_session(args.model)

    for i, f in enumerate(files, 1):
        print("[2/2] (%d/%d) %s" % (i, len(files), f.name))
        data = f.read_bytes()
        cut = remove(data, session=session, alpha_matting=args.alpha_matting)

        from io import BytesIO
        from PIL import Image
        img = Image.open(BytesIO(cut)).convert("RGBA")

        if bg_mode == "color":
            flat = Image.new("RGB", img.size, bg_color)
            flat.paste(img, (0, 0), img)
            img = flat
        elif bg_mode == "blur":
            original = Image.open(BytesIO(data)).convert("RGB").resize(img.size)
            from PIL import ImageFilter
            blurred = original.filter(ImageFilter.GaussianBlur(radius=max(img.size) // 40))
            blurred.paste(img, (0, 0), img)
            img = blurred

        out = outdir / (f.stem + "_nobg.png")
        img.save(out, "PNG")
        print("      -> %s" % out)

    print("\n[تمام] %d صورة في: %s" % (len(files), outdir))


if __name__ == "__main__":
    main()
