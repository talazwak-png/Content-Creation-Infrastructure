#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
01_transcribe.py
================
تحويل أي صوت أو فيديو لترجمة نصية (.srt و .txt و .vtt) بوقت لكل جملة.
شغال أوفلاين 100% على جهازك، بموديل Whisper مفتوح المصدر عن طريق faster-whisper.

بياخد صوت أو فيديو (mp3, wav, m4a, mp4, mov ...) وبيطلّع:
  - ملف .srt  جاهز يتحرق على الفيديو
  - ملف .txt  النص بس (يتحط في توليد الصور أو في وصف الفيديو)
  - ملف .vtt  لو هترفع على يوتيوب

التسطيب (مرة واحدة):
  pip install faster-whisper

الاستخدام:
  python3 Audio/01_transcribe.py --audio output/voice.wav
  python3 Audio/01_transcribe.py --audio output/voice.wav --language ar --model small
  python3 Audio/01_transcribe.py --audio output/ --model medium      # فولدر كامل

الموديلات (من الأصغر للأكبر، الأكبر أدق وأبطأ):
  tiny  base  small  medium  large-v3
  ابدأ بـ small. لو عربي وطلعت أخطاء كتير، جرّب medium.

أول تشغيل بينزّل الموديل لوحده (من 75 ميجا لـ 1.5 جيجا حسب الحجم).
"""

import argparse
import sys
from pathlib import Path

# امتدادات الصوت والفيديو اللي بنقبلها
EXTS = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".opus", ".mp4", ".mov", ".mkv", ".webm"}


def fmt_time(seconds, sep=","):
    """ثواني -> 00:00:01,500 (صيغة SRT) أو 00:00:01.500 (صيغة VTT)."""
    if seconds < 0:
        seconds = 0
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return "%02d:%02d:%02d%s%03d" % (h, m, s, sep, ms)


def build_cues(segments, max_chars, max_seconds):
    """
    بياخد كلمات Whisper ويقسّمها لسطور قصيرة تصلح للكابشن
    (سطر طويل على الموبايل بيبقى مقروء بصعوبة).
    """
    cues = []
    buf_words, buf_start, buf_end = [], None, None

    def flush():
        nonlocal buf_words, buf_start, buf_end
        if buf_words:
            text = " ".join(w.word.strip() for w in buf_words).strip()
            if text:
                cues.append({"start": buf_start, "end": buf_end, "text": text})
        buf_words, buf_start, buf_end = [], None, None

    for seg in segments:
        words = getattr(seg, "words", None) or []
        if not words:
            # مفيش توقيت كلمات، نستخدم الجملة زي ما هي
            flush()
            text = seg.text.strip()
            if text:
                cues.append({"start": seg.start, "end": seg.end, "text": text})
            continue
        for w in words:
            if buf_start is None:
                buf_start = w.start
            buf_words.append(w)
            buf_end = w.end
            current_len = len(" ".join(x.word.strip() for x in buf_words))
            if current_len >= max_chars or (buf_end - buf_start) >= max_seconds:
                flush()
    flush()
    return cues


def write_srt(cues, path):
    lines = []
    for i, c in enumerate(cues, 1):
        lines.append(str(i))
        lines.append("%s --> %s" % (fmt_time(c["start"]), fmt_time(c["end"])))
        lines.append(c["text"])
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def write_vtt(cues, path):
    lines = ["WEBVTT", ""]
    for c in cues:
        lines.append("%s --> %s" % (fmt_time(c["start"], "."), fmt_time(c["end"], ".")))
        lines.append(c["text"])
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def collect_inputs(target):
    p = Path(target)
    if p.is_dir():
        files = sorted(f for f in p.rglob("*") if f.suffix.lower() in EXTS)
        if not files:
            sys.exit("[خطأ] مفيش ملفات صوت/فيديو في الفولدر: %s" % p)
        return files
    if not p.exists():
        sys.exit("[خطأ] الملف مش موجود: %s" % p)
    return [p]


def main():
    ap = argparse.ArgumentParser(description="تفريغ صوت/فيديو لترجمة بوقت، أوفلاين.")
    ap.add_argument("--audio", required=True, help="ملف أو فولدر صوت/فيديو")
    ap.add_argument("--model", default="small",
                    help="tiny | base | small | medium | large-v3 (افتراضي small)")
    ap.add_argument("--language", default=None,
                    help="لغة الكلام: ar / en / ... (سيبه فاضي وهو هيتعرف لوحده)")
    ap.add_argument("--outdir", default="output", help="فولدر الحفظ")
    ap.add_argument("--max-chars", type=int, default=42, help="أقصى طول للسطر الواحد")
    ap.add_argument("--max-seconds", type=float, default=6.0, help="أقصى مدة للسطر الواحد")
    ap.add_argument("--formats", default="srt,txt,vtt", help="srt,txt,vtt أو أي منهم")
    args = ap.parse_args()

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("[خطأ] faster-whisper مش متسطّب.\n  ثبّته بـ: pip install faster-whisper")

    files = collect_inputs(args.audio)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    formats = set(f.strip().lower() for f in args.formats.split(",") if f.strip())

    print("[1/3] بحمّل موديل %s (أول مرة بس بينزل، استحمل شوية) ..." % args.model)
    model = WhisperModel(args.model, device="auto", compute_type="int8")

    for idx, f in enumerate(files, 1):
        print("\n[2/3] (%d/%d) بفرّغ: %s" % (idx, len(files), f.name))
        segments, info = model.transcribe(
            str(f),
            language=args.language,
            beam_size=5,
            vad_filter=True,                    # يشيل السكتات والضجة
            word_timestamps=True,               # توقيت لكل كلمة = كابشن أدق
            condition_on_previous_text=False,   # يقلل تكرار الجمل
        )
        segments = list(segments)               # faster-whisper بيرجّع generator
        lang = getattr(info, "language", "?")
        prob = getattr(info, "language_probability", 0) or 0
        print("      اللغة: %s (ثقة %.0f%%)، مدة الصوت: %.1f ثانية" % (lang, prob * 100, info.duration))

        cues = build_cues(segments, args.max_chars, args.max_seconds)
        stem = f.stem
        made = []
        if "srt" in formats:
            p = outdir / (stem + ".srt"); write_srt(cues, p); made.append(p)
        if "vtt" in formats:
            p = outdir / (stem + ".vtt"); write_vtt(cues, p); made.append(p)
        if "txt" in formats:
            p = outdir / (stem + ".txt")
            p.write_text("\n".join(c["text"] for c in cues) + "\n", encoding="utf-8")
            made.append(p)

        print("[3/3] اتحفظ: " + ", ".join(str(m) for m in made))

    print("\n[تمام] الخطوة اللي بعدها، تحرق الترجمة على الفيديو:")
    print("  bash Video_Automation/02_burn_subtitles.sh --video output/video.mp4 --srt output/voice.srt")


if __name__ == "__main__":
    main()
