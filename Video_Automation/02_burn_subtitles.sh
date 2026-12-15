#!/usr/bin/env bash
# ===========================================================================
# 02_burn_subtitles.sh
# بيحرق الترجمة (SRT) على أي فيديو عندك، بخط عربي وتنسيق نضيف.
# مفيد لو عندك فيديو متصوّر بالفعل ومحتاج كابشن بس.
#
# الاستخدام:
#   bash Video_Automation/02_burn_subtitles.sh --video input.mp4 --srt subs.srt
#   bash Video_Automation/02_burn_subtitles.sh --video in.mp4 --srt s.srt --out out.mp4 \
#        --font "Noto Kufi Arabic" --size 60 --margin 260
#
# الخيارات:
#   --video FILE        الفيديو الأصلي (إجباري)
#   --srt FILE          ملف الترجمة (إجباري)
#   --out FILE          الناتج (افتراضي: <اسم الفيديو>_subtitled.mp4)
#   --font NAME         اسم الخط زي ما هو في النظام (افتراضي: Noto Naskh Arabic)
#   --size N            حجم الخط (افتراضي 54)
#   --margin N          المسافة من تحت بالبكسل (افتراضي 220)
#   --color HEX         لون الخط (افتراضي FFFFFF أبيض)
# ===========================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

VIDEO=""; SRT=""; OUT=""; FONT=""; SIZE="60"; MARGIN="280"; COLOR="FFFFFF"
while [ $# -gt 0 ]; do
  case "$1" in
    --video) VIDEO="$2"; shift 2 ;;
    --srt) SRT="$2"; shift 2 ;;
    --out) OUT="$2"; shift 2 ;;
    --font) FONT="$2"; shift 2 ;;
    --size) SIZE="$2"; shift 2 ;;
    --margin) MARGIN="$2"; shift 2 ;;
    --color) COLOR="$2"; shift 2 ;;
    -h|--help) sed -n '2,22p' "$0"; exit 0 ;;
    *) echo "[خطأ] خيار مش معروف: $1"; exit 1 ;;
  esac
done

command -v ffmpeg >/dev/null || { echo "[خطأ] ffmpeg مش متسطّب"; exit 1; }
[ -z "$VIDEO" ] && { echo "[خطأ] لازم --video"; exit 1; }
[ -z "$SRT" ]   && { echo "[خطأ] لازم --srt"; exit 1; }
[ -f "$VIDEO" ] || { echo "[خطأ] الفيديو مش موجود: $VIDEO"; exit 1; }
[ -f "$SRT" ]   || { echo "[خطأ] الترجمة مش موجودة: $SRT"; exit 1; }

if [ -z "$OUT" ]; then
  BASE="${VIDEO%.*}"
  OUT="${BASE}_subtitled.mp4"
fi

if [ -z "$FONT" ]; then
  # بنقارن بنص bash مباشر (case) مش بأنبوب grep، لأن pipefail بيخلي الأنبوب
  # يفشل لما grep -q يقفل بدري، والنتيجة تبقى عشوائية.
  SYSTEM_FONTS=""
  command -v fc-list >/dev/null 2>&1 && SYSTEM_FONTS=$(fc-list 2>/dev/null || true)
  case "$SYSTEM_FONTS" in
    *"Noto Naskh Arabic"*) FONT="Noto Naskh Arabic" ;;
    *"Noto Sans Arabic"*)  FONT="Noto Sans Arabic" ;;
    *"Amiri"*)            FONT="Amiri" ;;
    *"DejaVu Sans"*)       FONT="DejaVu Sans"
                           echo "[تحذير] مفيش خط عربي نضيف. نزّل Noto Naskh Arabic أو استخدم --font" ;;
    *) FONT="DejaVu Sans" ;;
  esac
fi

TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
OUT_ABS=$(python3 -c "import os,sys;print(os.path.abspath(sys.argv[1]))" "$OUT")
VIDEO_ABS=$(python3 -c "import os,sys;print(os.path.abspath(sys.argv[1]))" "$VIDEO")
mkdir -p "$(dirname "$OUT")"

# بنقرا مقاس الفيديو عشان الكابشن يتحسب على أساسه بالبكسل
W=$(ffprobe -v error -select_streams v:0 -show_entries stream=width -of csv=p=0 "$VIDEO_ABS")
H=$(ffprobe -v error -select_streams v:0 -show_entries stream=height -of csv=p=0 "$VIDEO_ABS")

# نحوّل SRT لـ ASS بالمقاس المظبوط (نفس سبب 01_audio_images_to_video.sh)
python3 "$SCRIPT_DIR/srt_to_ass.py" --srt "$SRT" --out "$TMP/captions.ass" \
  --size "${W}x${H}" --font "$FONT" --size-px "$SIZE" --margin-v "$MARGIN" \
  --color "$COLOR" --box >/dev/null

echo "بحرق الترجمة بخط: $FONT (حجم $SIZE)"
( cd "$TMP" && ffmpeg -y -loglevel error -i "$VIDEO_ABS" \
    -vf "subtitles=captions.ass" \
    -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -c:a copy -movflags +faststart "$OUT_ABS" )

echo "[تمام] الفيديو بالكابشن: $OUT"
