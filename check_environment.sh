#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# سكربت بيقولك إيه اللي متسطّب وإيه اللي ناقص على جهازك.
# شغّله الأول قبل أي حاجة:  bash check_environment.sh
# ---------------------------------------------------------------------------
set -u
GREEN='\033[0;32m'; RED='\033[0;31m'; YELLOW='\033[1;33m'; NC='\033[0m'
ok()   { printf "${GREEN}[تمام]${NC} %s\n" "$1"; }
miss() { printf "${RED}[ناقص]${NC} %s\n" "$1"; }
warn() { printf "${YELLOW}[ملاحظة]${NC} %s\n" "$1"; }

echo "=============================================="
echo " فحص البيئة: Content-Creation-Infrastructure"
echo "=============================================="
echo
echo "--- الأساسيات ---"
if command -v ffmpeg >/dev/null 2>&1; then
  ok "ffmpeg: $(ffmpeg -version | head -1 | cut -d' ' -f1-3)"
else
  miss "ffmpeg مش متسطّب. ثبّته من https://ffmpeg.org/download.html أو: sudo apt install ffmpeg"
fi
if command -v ffprobe >/dev/null 2>&1; then ok "ffprobe موجود"; else miss "ffprobe مش موجود (بييجي مع ffmpeg)"; fi
if command -v python3 >/dev/null 2>&1; then
  ok "python3: $(python3 --version 2>&1)"
else
  miss "python3 مش متسطّب. نزّله من https://www.python.org/downloads/"
fi
if command -v git >/dev/null 2>&1; then ok "git موجود"; else miss "git مش متسطّب (مش ضروري للتشغيل، ضروري بس للرفع على GitHub)"; fi

echo
echo "--- مكتبات بايثون (كل واحدة اختيارية، بس بتفتح لك مرحلة) ---"
check_py() {
  if python3 -c "import $1" >/dev/null 2>&1; then ok "$2"; else miss "$2 (ثبّتها: pip install $3)"; fi
}
check_py PIL          "Pillow: معالجة الصور وتوليد السلايدات"        "pillow"
check_py faster_whisper "faster-whisper: تفريغ الصوت لترجمة"          "faster-whisper"
check_py rembg        "rembg: إزالة خلفية الصور"                      "rembg onnxruntime"
check_py piper        "piper-tts: تحويل النص لصوت محلي"               "piper-tts"

echo
echo "--- أدوات مساعدة (اختيارية) ---"
for t in sox yt-dlp ollama; do
  if command -v "$t" >/dev/null 2>&1; then ok "$t موجود"; else warn "$t مش موجود (مش ضروري، بس مفيد)"; fi
done

echo
echo "--- خطوط عربي (مهمة للكابشن والأند كارد) ---"
if command -v fc-list >/dev/null 2>&1; then
  if fc-list :lang=ar 2>/dev/null | grep -qi .; then
    ok "في خطوط عربي على الجهاز، مثال:"
    fc-list :lang=ar family 2>/dev/null | head -3 | sed 's/^/      /'
  else
    warn "مفيش خطوط عربي. نزّل خط Noto Naskh Arabic من https://fonts.google.com/noto/specimen/Noto+Naskh+Arabic"
  fi
else
  warn "أمر fc-list مش موجود، مش قادر أتحقق من الخطوط"
fi

echo
echo "=============================================="
echo " الخلاصة: اللي مكتوب [ناقص] هو اللي محتاج تسطّبه."
echo " كل التفاصيل في README.md جوه كل فولدر."
echo "=============================================="
