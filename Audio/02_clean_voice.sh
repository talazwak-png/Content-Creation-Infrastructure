#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# 02_clean_voice.sh
# تنضيف الصوت: تشيل الضجة والوشوشة، تظبط المستوى، و(اختياري) تقص السكتات.
#
# كل حاجة بـ ffmpeg، مفيش أي خدمة خارجية ومفيش فلوس.
#
# الاستخدام:
#   bash Audio/02_clean_voice.sh --in output/voice_raw.wav --out output/voice_clean.wav
#   bash Audio/02_clean_voice.sh --in raw.wav --out clean.wav --trim-silence
#
# اللي بيعمله بالترتيب:
#   1. highpass 80Hz   : يشيل الدمدمة والزنة المنخفضة
#   2. lowpass 12kHz   : يشيل الهسيس العالي
#   3. afftdn          : يشيل الوشوشة الثابتة (مروحة، تكييف، ضجة خلفية)
#   4. loudnorm        : يوحّد المستوى على معيار -16 LUFS (معيار النشر)
#   5. silenceremove   : (لو طلبت --trim-silence) يشيل السكتات الطويلة
# ---------------------------------------------------------------------------
set -euo pipefail

IN=""; OUT=""; TRIM=0; LUFS="-16"
while [ $# -gt 0 ]; do
  case "$1" in
    --in) IN="$2"; shift 2 ;;
    --out) OUT="$2"; shift 2 ;;
    --lufs) LUFS="$2"; shift 2 ;;
    --trim-silence) TRIM=1; shift ;;
    -h|--help) sed -n '2,25p' "$0"; exit 0 ;;
    *) echo "خيار مش معروف: $1"; exit 1 ;;
  esac
done

[ -z "$IN" ] && { echo "[خطأ] لازم تحدد --in"; exit 1; }
[ ! -f "$IN" ] && { echo "[خطأ] الملف مش موجود: $IN"; exit 1; }
[ -z "$OUT" ] && OUT="${IN%.*}_clean.wav"
command -v ffmpeg >/dev/null || { echo "[خطأ] ffmpeg مش متسطّب"; exit 1; }
mkdir -p "$(dirname "$OUT")"

echo "[1/3] بنضّف الصوت: $IN"

# بنعمل resample لـ 48kHz الأول، لأن lowpass لازم يكون أقل من نصف تردد العينة
FILTER="aresample=48000,highpass=f=80,lowpass=f=12000,afftdn=nf=-25"
if [ "$TRIM" -eq 1 ]; then
  FILTER="$FILTER,silenceremove=stop_periods=-1:stop_duration=0.4:stop_threshold=-40dB:detection=peak"
fi

echo "[2/3] بظبط المستوى على $LUFS LUFS"
STATS=$(ffmpeg -hide_banner -nostats -i "$IN" -af "$FILTER,loudnorm=I=$LUFS:TP=-1.5:LRA=11:print_format=json" -f null - 2>&1 | tail -n 30)

if echo "$STATS" | grep -q '"input_i"'; then
  I=$(echo "$STATS" | grep '"input_i"' | sed 's/.*: "\(.*\)".*/\1/')
  TP=$(echo "$STATS" | grep '"input_tp"' | sed 's/.*: "\(.*\)".*/\1/')
  LRA=$(echo "$STATS" | grep '"input_lra"' | sed 's/.*: "\(.*\)".*/\1/')
  TH=$(echo "$STATS" | grep '"input_thresh"' | sed 's/.*: "\(.*\)".*/\1/')
  OFF=$(echo "$STATS" | grep '"target_offset"' | sed 's/.*: "\(.*\)".*/\1/')
  LN="loudnorm=I=$LUFS:TP=-1.5:LRA=11:measured_I=$I:measured_TP=$TP:measured_LRA=$LRA:measured_thresh=$TH:offset=$OFF:linear=true"
else
  echo "[ملاحظة] القياس مظبطش، هستخدم loudnorm مباشر."
  LN="loudnorm=I=$LUFS:TP=-1.5:LRA=11"
fi

echo "[3/3] بكتب الملف النهائي: $OUT"
ffmpeg -hide_banner -loglevel warning -y -i "$IN" -af "$FILTER,$LN" -ar 48000 -ac 1 -c:a pcm_s16le "$OUT"

echo
echo "[تمام] الصوت النضيف: $OUT"
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "$OUT" | sed 's/^/   /'
echo
echo "الخطوة اللي بعدها:"
echo "  python3 Audio/01_transcribe.py --audio $OUT --language ar"
