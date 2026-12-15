#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
srt_to_ass.py
=============
بيحوّل ملف ترجمة SRT لملف ASS بتنسيق محدد بالمقاس بالظبط (بكسل).

ليه محتاجينه؟ لأن لو حرقنا SRT مباشرة بـ ffmpeg، حجم الخط والمسافات بتتحسب
على مقياس داخلي قديم، فبتطلع الكابشن ضخم أو طالع بره الشاشة.
ملف ASS بنحدد فيه المقاس (1080x1920) والخط بالبكسل، فبيطلع مظبوط.

الاستخدام:
  python3 Video_Automation/srt_to_ass.py --srt captions.srt --out captions.ass
  python3 Video_Automation/srt_to_ass.py --srt s.srt --out s.ass --size 1080x1920 \
      --font "Noto Naskh Arabic" --size-px 54 --margin-v 260 --box

بيستخدمه سكربتات المونتاج أوتوماتيك، مش لازم تشغله بنفسك.
"""

import argparse
import re
import sys
from pathlib import Path

TS = re.compile(r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})\s*-->\s*(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})")


def ass_time(h, m, s, ms):
    """00:00:01,500 -> 0:00:01.50"""
    cs = int(round(int(ms.ljust(3, "0")) / 10))
    return "%d:%02d:%02d.%02d" % (int(h), int(m), int(s), min(cs, 99))


def parse_srt(text):
    cues = []
    blocks = re.split(r"\n\s*\n", text.replace("\r\n", "\n").strip())
    for block in blocks:
        lines = [l for l in block.split("\n") if l.strip() != ""]
        if not lines:
            continue
        t_idx = None
        for i, line in enumerate(lines):
            if TS.search(line):
                t_idx = i
                break
        if t_idx is None:
            continue
        m = TS.search(lines[t_idx])
        start = ass_time(*m.groups()[0:4])
        end = ass_time(*m.groups()[4:8])
        body = " ".join(lines[t_idx + 1:]).strip()
        body = re.sub(r"<[^>]+>", "", body)          # يشيل وسوم HTML زي <i>
        body = body.replace("{", "(").replace("}", ")")  # {} محجوزة في ASS
        if body:
            cues.append((start, end, body))
    return cues


def build_ass(cues, size, font, size_px, margin_v, margin_lr, box, color, outline,
              outline_px, bold, align):
    W, H = size
    # ASS بيكتب الألوان بالشكل &HAABBGGRR
    def ass_color(hex_rgb, alpha="00"):
        h = hex_rgb.lstrip("#")
        r, g, b = h[0:2], h[2:4], h[4:6]
        return "&H%s%s%s%s" % (alpha.upper(), b.upper(), g.upper(), r.upper())

    primary = ass_color(color)
    outline_c = ass_color(outline)
    # لو box مطلوب: خلفية نص شبه شفافة ورا الكلام (بتخلي الكابشن مقروء على أي صورة)
    if box:
        border_style = 3
        back = ass_color("000000", alpha="66")   # أسود شفاف حوالي 60%
    else:
        border_style = 1
        back = ass_color("000000", alpha="00")

    header = """[Script Info]
; ملف ASS متولّد أوتوماتيك من SRT بواسطة srt_to_ass.py
ScriptType: v4.00+
PlayResX: %d
PlayResY: %d
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,%s,%d,%s,%s,%s,%s,%d,0,0,0,100,100,0,0,%d,%s,0,%d,%d,%d,%d,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" % (W, H, font, size_px, primary, primary, outline_c, back,
       -1 if bold else 0, border_style, outline_px, align, margin_lr, margin_lr, margin_v)

    events = []
    for start, end, body in cues:
        events.append("Dialogue: 0,%s,%s,Default,,0,0,0,,%s" % (start, end, body))
    return header + "\n".join(events) + "\n"


def main():
    ap = argparse.ArgumentParser(description="تحويل SRT لـ ASS بمقاس وخط مظبوطين.")
    ap.add_argument("--srt", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--size", default="1080x1920", help="مقاس الفيديو بالبكسل")
    ap.add_argument("--font", default="Noto Naskh Arabic")
    ap.add_argument("--size-px", type=int, default=54, help="حجم الخط بالبكسل")
    ap.add_argument("--margin-v", type=int, default=260, help="المسافة من تحت")
    ap.add_argument("--margin-lr", type=int, default=70, help="المسافة من الجنبين")
    ap.add_argument("--color", default="FFFFFF", help="لون الخط")
    ap.add_argument("--outline", default="000000", help="لون الحدود")
    ap.add_argument("--outline-px", type=int, default=3)
    ap.add_argument("--align", type=int, default=2, help="2 = تحت في النص، 5 = نص الشاشة")
    ap.add_argument("--box", action="store_true", help="خلفية شبه شفافة ورا الكلام")
    ap.add_argument("--no-bold", action="store_true")
    args = ap.parse_args()

    src = Path(args.srt)
    if not src.exists():
        sys.exit("[خطأ] ملف الترجمة مش موجود: %s" % src)

    try:
        W, H = [int(x) for x in args.size.lower().split("x")]
    except ValueError:
        sys.exit("[خطأ] --size لازم يكون زي 1080x1920")

    cues = parse_srt(src.read_text(encoding="utf-8-sig"))
    if not cues:
        sys.exit("[خطأ] مفيش جمل في ملف الترجمة، اتأكد إنه SRT سليم")

    ass = build_ass(cues, (W, H), args.font, args.size_px, args.margin_v, args.margin_lr,
                    args.box, args.color, args.outline, args.outline_px,
                    not args.no_bold, args.align)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(ass, encoding="utf-8")
    print("[تمام] %d جملة -> %s" % (len(cues), out))


if __name__ == "__main__":
    main()
