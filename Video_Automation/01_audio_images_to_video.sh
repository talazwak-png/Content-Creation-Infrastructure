#!/usr/bin/env bash
# ===========================================================================
# 01_audio_images_to_video.sh
# القلب بتاع المشروع: صوت + صور + ترجمة  ->  فيديو عمودي 1080x1920 بكابشن محروق
# وكارت نهاية في الآخر.
#
# كل حاجة بـ FFmpeg، مفيش أي خدمة مدفوعة.
#
# الاستخدام الأساسي:
#   bash Video_Automation/01_audio_images_to_video.sh \
#        --audio output/voice.wav \
#        --images output/slides \
#        --srt output/voice.srt \
#        --endcard output/endcard.png \
#        --out output/final.mp4
#
# كل الخيارات:
#   --audio FILE            ملف الصوت (إجباري)
#   --images DIR_OR_GLOB    فولدر صور أو باترن زي "img/*.jpg" (إجباري)
#   --srt FILE              ملف الترجمة اللي هيتحرق (اختياري)
#   --endcard FILE          صورة كارت النهاية (اختياري)
#   --out FILE              الفيديو الناتج (افتراضي output/final.mp4)
#   --seconds-per-image N   مدة كل صورة. لو سيبته، بيتحسب أوتوماتيك على طول الصوت
#   --endcard-seconds N     مدة كارت النهاية (افتراضي 3)
#   --fps N                 فريمات في الثانية (افتراضي 30)
#   --size WxH              المقاس (افتراضي 1080x1920)
#   --zoom 0|1              حركة الزوم البطيئة (افتراضي 1 = شغالة)
#   --caption-size N        حجم خط الكابشن (افتراضي 54)
#   --caption-font NAME     اسم الخط (افتراضي: Noto Naskh Arabic لو موجود)
#   --music FILE            موسيقى خلفية اختيارية بتتحط تحت الصوت
#   --music-volume F        مستوى الموسيقى من 0 لـ 1 (افتراضي 0.12)
#   --no-subs               من غير كابشن
#   --keep-temp             يسيب الملفات المؤقتة (للمراجعة)
#
# نصيحة: شغّله من جوه فولدر المشروع عشان المسارات تبقى سهلة.
# ===========================================================================
set -euo pipefail

# مسار الفولدر اللي فيه السكربت ده (عشان نلاقي srt_to_ass.py مهما شغّلته من أي مكان)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

AUDIO=""; IMAGES=""; SRT=""; ENDCARD=""; OUT="output/final.mp4"
SPI=""; END_SEC="3"; FPS="30"; SIZE="1080x1920"; ZOOM="1"
CAP_SIZE="60"; CAP_FONT=""; CAP_MARGIN="280"; MUSIC=""; MUSIC_VOL="0.12"; NO_SUBS=0; KEEP_TEMP=0

while [ $# -gt 0 ]; do
  case "$1" in
    --audio) AUDIO="$2"; shift 2 ;;
    --images) IMAGES="$2"; shift 2 ;;
    --srt) SRT="$2"; shift 2 ;;
    --endcard) ENDCARD="$2"; shift 2 ;;
    --out) OUT="$2"; shift 2 ;;
    --seconds-per-image) SPI="$2"; shift 2 ;;
    --endcard-seconds) END_SEC="$2"; shift 2 ;;
    --fps) FPS="$2"; shift 2 ;;
    --size) SIZE="$2"; shift 2 ;;
    --zoom) ZOOM="$2"; shift 2 ;;
    --caption-size) CAP_SIZE="$2"; shift 2 ;;
    --caption-margin) CAP_MARGIN="$2"; shift 2 ;;
    --caption-font) CAP_FONT="$2"; shift 2 ;;
    --music) MUSIC="$2"; shift 2 ;;
    --music-volume) MUSIC_VOL="$2"; shift 2 ;;
    --no-subs) NO_SUBS=1; shift ;;
    --keep-temp) KEEP_TEMP=1; shift ;;
    -h|--help) sed -n '2,45p' "$0"; exit 0 ;;
    *) echo "[خطأ] خيار مش معروف: $1"; exit 1 ;;
  esac
done

# ------------------------------ فحوصات -------------------------------------
command -v ffmpeg  >/dev/null || { echo "[خطأ] ffmpeg مش متسطّب"; exit 1; }
command -v ffprobe >/dev/null || { echo "[خطأ] ffprobe مش متسطّب"; exit 1; }
[ -z "$AUDIO" ]  && { echo "[خطأ] لازم --audio"; exit 1; }
[ -z "$IMAGES" ] && { echo "[خطأ] لازم --images"; exit 1; }
[ -f "$AUDIO" ]  || { echo "[خطأ] ملف الصوت مش موجود: $AUDIO"; exit 1; }
[ -n "$SRT" ] && [ ! -f "$SRT" ] && { echo "[خطأ] ملف الترجمة مش موجود: $SRT"; exit 1; }
[ -n "$ENDCARD" ] && [ ! -f "$ENDCARD" ] && { echo "[خطأ] كارت النهاية مش موجود: $ENDCARD"; exit 1; }
[ -n "$MUSIC" ] && [ ! -f "$MUSIC" ] && { echo "[خطأ] ملف الموسيقى مش موجود: $MUSIC"; exit 1; }

abspath() { python3 -c "import os,sys;print(os.path.abspath(sys.argv[1]))" "$1"; }
AUDIO_ABS=$(abspath "$AUDIO")
MUSIC_ABS=""
[ -n "$MUSIC" ] && MUSIC_ABS=$(abspath "$MUSIC")

W="${SIZE%x*}"; H="${SIZE#*x}"
case "$W$H" in *[!0-9]*) echo "[خطأ] --size لازم يكون زي 1080x1920"; exit 1 ;; esac

# ------------------------------ الصور --------------------------------------
shopt -s nullglob
IMGS=()
if [ -d "$IMAGES" ]; then
  for f in "$IMAGES"/*.jpg "$IMAGES"/*.jpeg "$IMAGES"/*.png "$IMAGES"/*.webp "$IMAGES"/*.JPG "$IMAGES"/*.PNG; do
    IMGS+=("$f")
  done
else
  for f in $IMAGES; do IMGS+=("$f"); done
fi
shopt -u nullglob
N=${#IMGS[@]}
[ "$N" -eq 0 ] && { echo "[خطأ] مفيش صور في: $IMAGES"; exit 1; }

# ------------------------------ المدة --------------------------------------
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$AUDIO" | cut -d. -f1)
[ -z "$DUR" ] && { echo "[خطأ] مش قادر أقرأ مدة الصوت"; exit 1; }
if [ -z "$SPI" ]; then
  SPI=$(python3 -c "print(max(1.5, round($DUR/$N, 2)))")
fi
echo "==================================================="
echo " الصور: $N   |   مدة الصوت: ${DUR}s   |   كل صورة: ${SPI}s"
echo " المقاس: ${W}x${H} @ ${FPS}fps"
echo "==================================================="

TMP=$(mktemp -d)
cleanup() { if [ "$KEEP_TEMP" -eq 1 ]; then echo "[ملاحظة] الملفات المؤقتة في: $TMP"; else rm -rf "$TMP"; fi; }
trap cleanup EXIT

mkdir -p "$(dirname "$OUT")"
# بنحوّل مسار الخروج لمسار مطلق عشان نقدر نشتغل من الفولدر المؤقت بأمان
OUT_ABS=$(abspath "$OUT")

# ------------------------- 1) كل صورة -> كليب ------------------------------
# بنكبّر الصورة شوية الأول عشان حركة الزوم تبقى ناعمة مش مقطّعة
SW=$((W * 13 / 10)); SH=$((H * 13 / 10))

i=0
for img in "${IMGS[@]}"; do
  i=$((i+1))
  FRAMES=$(python3 -c "print(max(2, int(round($SPI*$FPS))))")
  CLIP="$TMP/clip_$(printf '%03d' $i).mp4"
  echo "[1/3] صورة $i/$N -> كليب (${SPI}s)"

  if [ "$ZOOM" = "1" ]; then
    # لو رقم الصورة فردي: زوم داخل، لو زوجي: زوم خارج (شكل أحلى من تكرار نفس الحركة)
    if [ $((i % 2)) -eq 1 ]; then
      ZEXPR="min(1.0+0.12*on/$FRAMES,1.12)"
    else
      ZEXPR="max(1.12-0.12*on/$FRAMES,1.0)"
    fi
    VF="scale=${SW}:${SH}:force_original_aspect_ratio=increase,crop=${SW}:${SH},zoompan=z='${ZEXPR}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=${FRAMES}:s=${W}x${H}:fps=${FPS},format=yuv420p"
    ffmpeg -y -loglevel error -i "$img" -vf "$VF" -frames:v "$FRAMES" \
      -c:v libx264 -preset veryfast -crf 20 -an "$CLIP"
  else
    VF="scale=${W}:${H}:force_original_aspect_ratio=increase,crop=${W}:${H},format=yuv420p"
    ffmpeg -y -loglevel error -loop 1 -t "$SPI" -i "$img" -vf "$VF" -r "$FPS" \
      -c:v libx264 -preset veryfast -crf 20 -an "$CLIP"
  fi
  echo "file '$CLIP'" >> "$TMP/list.txt"
done

# ------------------------- 2) كارت النهاية ---------------------------------
if [ -n "$ENDCARD" ]; then
  echo "[2/3] كارت النهاية (${END_SEC}s)"
  ffmpeg -y -loglevel error -loop 1 -t "$END_SEC" -i "$ENDCARD" \
    -vf "scale=${W}:${H}:force_original_aspect_ratio=increase,crop=${W}:${H},format=yuv420p,fade=t=in:st=0:d=0.5" \
    -r "$FPS" -c:v libx264 -preset veryfast -crf 20 -an "$TMP/clip_end.mp4"
  echo "file '$TMP/clip_end.mp4'" >> "$TMP/list.txt"
else
  echo "[2/3] مفيش كارت نهاية، بنكمّل"
fi

# ------------------------- 3) لصق + كابشن + صوت ----------------------------
echo "[3/3] بلزق الكليبات وبحط الكابشن والصوت"
ffmpeg -y -loglevel error -f concat -safe 0 -i "$TMP/list.txt" -c copy "$TMP/slideshow.mp4" 2>/dev/null || {
  echo "[ملاحظة] اللصق السريع فشل، بلزق بإعادة ترميز"
  ffmpeg -y -loglevel error -f concat -safe 0 -i "$TMP/list.txt" \
    -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p "$TMP/slideshow.mp4"
}

# اسم الخط: بنجرّب خط عربي موجود على الجهاز
if [ -z "$CAP_FONT" ]; then
  # ملاحظة: بنقارن بنص bash مباشر (case) مش بأنبوب grep، لأن pipefail بيخلي
  # الأنبوب يفشل لما grep -q يقفل بدري، والنتيجة تبقى عشوائية.
  SYSTEM_FONTS=""
  command -v fc-list >/dev/null 2>&1 && SYSTEM_FONTS=$(fc-list 2>/dev/null || true)
  case "$SYSTEM_FONTS" in
    *"Noto Naskh Arabic"*) CAP_FONT="Noto Naskh Arabic" ;;
    *"Noto Sans Arabic"*)  CAP_FONT="Noto Sans Arabic" ;;
    *"Noto Kufi Arabic"*)  CAP_FONT="Noto Kufi Arabic" ;;
    *"Amiri"*)            CAP_FONT="Amiri" ;;
    *"DejaVu Sans"*)       CAP_FONT="DejaVu Sans"
                           echo "[تحذير] مفيش خط عربي نضيف. نزّل Noto Naskh Arabic أو استخدم --caption-font" ;;
    *) CAP_FONT="DejaVu Sans" ;;
  esac
fi

VF_CHAIN="null"
if [ -n "$SRT" ] && [ "$NO_SUBS" -eq 0 ]; then
  # بنحوّل SRT لـ ASS الأول: كده الحجم والمسافات بتتحسب بالبكسل على مقاس الفيديو،
  # ولو حرقنا SRT مباشرة ffmpeg بيطلع الكابشن ضخم أو طالع بره الشاشة.
  python3 "$SCRIPT_DIR/srt_to_ass.py" --srt "$SRT" --out "$TMP/captions.ass" \
    --size "${W}x${H}" --font "$CAP_FONT" --size-px "$CAP_SIZE" \
    --margin-v "$CAP_MARGIN" --box >/dev/null
  VF_CHAIN="subtitles=captions.ass"
  echo "    الكابشن: خط ${CAP_FONT}، حجم ${CAP_SIZE}، مسافة ${CAP_MARGIN} من تحت"
else
  echo "    من غير كابشن"
fi

if [ -n "$MUSIC" ]; then
  echo "    موسيقى خلفية: $MUSIC (مستوى $MUSIC_VOL)"
  ( cd "$TMP" && ffmpeg -y -loglevel error -i "$TMP/slideshow.mp4" -i "$AUDIO_ABS" -i "$MUSIC_ABS" \
    -filter_complex "[0:v]${VF_CHAIN}[v];[2:a]volume=${MUSIC_VOL}[m];[1:a][m]amix=inputs=2:duration=first:dropout_transition=0[a]" \
    -map "[v]" -map "[a]" \
    -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k \
    -movflags +faststart "$OUT_ABS" )
else
  ( cd "$TMP" && ffmpeg -y -loglevel error -i "$TMP/slideshow.mp4" -i "$AUDIO_ABS" \
      -vf "$VF_CHAIN" -map 0:v -map 1:a \
      -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k \
      -movflags +faststart "$OUT_ABS" )
fi

echo
echo "==================================================="
echo " [تمام] الفيديو جاهز: $OUT"
ffprobe -v error -show_entries format=duration,size:stream=width,height,codec_name \
  -of default=nw=1 "$OUT_ABS" | sed 's/^/   /'
echo "==================================================="
echo "ارفع الملف ده على تيك توك / ريلز / شورتس."
