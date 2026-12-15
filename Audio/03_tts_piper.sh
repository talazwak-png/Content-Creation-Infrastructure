#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# 03_tts_piper.sh
# تحويل نص مكتوب لصوت بشري، محليًا وعلى جهازك، مجانًا (Piper TTS).
#
# ليه Piper؟ لأنه بيشتغل على CPU عادي، سريع، وفيه أصوات عربي جاهزة.
#
# التسطيب (مرة واحدة):
#   pip install piper-tts
#
# الاستخدام:
#   # 1) نزّل صوت عربي (مرة واحدة، حوالي 60 ميجا):
#   bash Audio/03_tts_piper.sh --download ar_JO-kareem-low
#
#   # 2) حوّل نص لصوت:
#   bash Audio/03_tts_piper.sh --text output/narration.txt --out output/voice.wav
#
#   # 3) نص مباشر من غير ملف:
#   bash Audio/03_tts_piper.sh --text-string "أهلاً بيك، ده فيديو تجريبي" --out out.wav
#
# سرعة الكلام: --speed 1.15 (أسرع)، --speed 0.9 (أهدى)
# ---------------------------------------------------------------------------
set -euo pipefail

VOICES_DIR="${PIPER_VOICES_DIR:-models/piper}"
HF_BASE="https://huggingface.co/rhasspy/piper-voices/resolve/main"

voice_path() {
  case "$1" in
    ar_JO-kareem-low)     echo "ar/ar_JO/kareem/low/ar_JO-kareem-low" ;;
    ar_JO-kareem-medium)  echo "ar/ar_JO/kareem/medium/ar_JO-kareem-medium" ;;
    en_US-lessac-medium)  echo "en/en_US/lessac/medium/en_US-lessac-medium" ;;
    en_US-amy-medium)     echo "en/en_US/amy/medium/en_US-amy-medium" ;;
    en_GB-alba-medium)    echo "en/en_GB/alba/medium/en_GB-alba-medium" ;;
    *) echo "" ;;
  esac
}

download_voice() {
  local name="$1" path onnx
  path="$(voice_path "$name")"
  if [ -z "$path" ]; then
    echo "[خطأ] الصوت ده مش في القائمة. المتاح:"
    echo "  ar_JO-kareem-low  ar_JO-kareem-medium"
    echo "  en_US-lessac-medium  en_US-amy-medium  en_GB-alba-medium"
    echo "  أي صوت تاني من هنا: https://huggingface.co/rhasspy/piper-voices"
    exit 1
  fi
  mkdir -p "$VOICES_DIR"
  onnx="$VOICES_DIR/$name.onnx"
  echo "[1/2] بنزّل $name ..."
  curl -L --fail --progress-bar -o "$onnx" "$HF_BASE/$path.onnx"
  curl -L --fail --progress-bar -o "$onnx.json" "$HF_BASE/$path.onnx.json"
  echo "[2/2] تمام، الصوت اتحفظ في: $onnx"
}

TEXT_FILE=""; TEXT_STRING=""; OUT="output/voice.wav"; VOICE="ar_JO-kareem-low"
SPEED="1.0"; DO_DOWNLOAD=""
while [ $# -gt 0 ]; do
  case "$1" in
    --text) TEXT_FILE="$2"; shift 2 ;;
    --text-string) TEXT_STRING="$2"; shift 2 ;;
    --out) OUT="$2"; shift 2 ;;
    --voice) VOICE="$2"; shift 2 ;;
    --speed) SPEED="$2"; shift 2 ;;
    --download) DO_DOWNLOAD="$2"; shift 2 ;;
    --list-voices) echo "ar_JO-kareem-low  ar_JO-kareem-medium  en_US-lessac-medium  en_US-amy-medium  en_GB-alba-medium"; exit 0 ;;
    -h|--help) sed -n '2,24p' "$0"; exit 0 ;;
    *) echo "خيار مش معروف: $1"; exit 1 ;;
  esac
done

if [ -n "$DO_DOWNLOAD" ]; then download_voice "$DO_DOWNLOAD"; exit 0; fi

PIPER_BIN=""
for cand in piper "$HOME/.local/bin/piper"; do
  if command -v "$cand" >/dev/null 2>&1 || [ -x "$cand" ]; then PIPER_BIN="$cand"; break; fi
done
if [ -z "$PIPER_BIN" ]; then
  echo "[خطأ] piper مش متسطّب. ثبّته بـ:  pip install piper-tts"
  echo "       وبعدها نزّل صوت:  bash Audio/03_tts_piper.sh --download ar_JO-kareem-low"
  exit 1
fi

MODEL="$VOICES_DIR/$VOICE.onnx"
if [ ! -f "$MODEL" ]; then
  echo "[ملاحظة] الصوت مش موجود، بنزّله دلوقتي."
  download_voice "$VOICE"
fi

if [ -n "$TEXT_STRING" ]; then
  printf '%s\n' "$TEXT_STRING" > "/tmp/_piper_text_$$.txt"
  TEXT_FILE="/tmp/_piper_text_$$.txt"
fi
[ -z "$TEXT_FILE" ] && { echo "[خطأ] لازم --text أو --text-string"; exit 1; }
[ ! -f "$TEXT_FILE" ] && { echo "[خطأ] ملف النص مش موجود: $TEXT_FILE"; exit 1; }

mkdir -p "$(dirname "$OUT")"
echo "[1/2] بنحوّل النص لصوت بالصوت: $VOICE"

LEN_SCALE=$(python3 -c "print(round(1/$SPEED, 3))" 2>/dev/null || echo "1.0")

"$PIPER_BIN" --model "$MODEL" --config "$MODEL.json" \
  --output_file "$OUT" --length_scale "$LEN_SCALE" --sentence_silence 0.35 \
  < "$TEXT_FILE"

echo "[2/2] تمام: $OUT"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT" | sed 's/^/   المدة: /;s/$/ ثانية/'
echo
echo "الخطوة اللي بعدها:"
echo "  python3 Audio/01_transcribe.py --audio $OUT --language ar"
