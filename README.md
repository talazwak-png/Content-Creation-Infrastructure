# Content-Creation-Infrastructure

**بنية تحتية كاملة لصناعة المحتوى، كلها مفتوحة المصدر ومجانية.**

الريبو ده فيه كل الأدوات اللي محتاجها عشان تطلع فيديو من الصفر: من الفكرة،
للسكريبت، للصوت، للصور، للمونتاج والترجمة، لحد الفيديو النهائي.

مفيش اشتراك، مفيش API key، مفيش حساب مدفوع، ومفيش حاجة بتطلع من جهازك.

---

## الفكرة في سطر

أربع مراحل، كل مرحلة ليها فولدر فيه تلات حاجات:
1. **قائمة الأدوات** المفتوحة المصدر اللي بتعمل الشغل ده فعلًا.
2. **شرح بسيط** لكل أداة: بتعمل إيه، ورخصتها إيه، وتتحط فين في الشغل.
3. **قوالب جاهزة** تشغّلها بأمر واحد، ومجرّبة فعلًا.

---

## الخريطة

| الفولدر | المرحلة | بتحل مشكلة إيه |
|---|---|---|
| [`Scripts/`](Scripts/) | الأفكار والبحث والكتابة | "الفيديو هيتكلم عن إيه؟" |
| [`Audio/`](Audio/) | الصوت | "مين هيقول الكلام، والصوت نضيف؟" |
| [`Visuals/`](Visuals/) | الصور | "الشاشة هتعرض إيه؟" |
| [`Video_Automation/`](Video_Automation/) | المونتاج والتصدير | "إزاي يطلع فيديو واحد جاهز للنشر؟" |

---

## إزاي المراحل بتتوصل ببعض (خط الإنتاج)

```
  [1] Scripts              [2] Audio                [3] Visuals           [4] Video_Automation
  فكرة + بحث                نص -> صوت                صور / سلايدات          مونتاج + كابشن
  مسودة سكريبت   ──────>   تنضيف الصوت    ──────>   إزالة خلفية   ──────>  كارت نهاية
        │                        │                       │                      │
        │                        └── تفريغ (Whisper) ───┴── ملف SRT ──────────>│
        └──────────────── narration.txt ───────────────────────────────────────┘
                                                                              │
                                                                        فيديو MP4
                                                                       1080x1920
```

بالمختصر: **ملف موضوع** بيدخل على مرحلة السكريبت، بيطلع **نص**، النص بيتحول
**صوت**، بيتفرّغ لـ **ترجمة**، بيتجابله **صور**، وكله بيتجمع في **فيديو**.

---

## أول فيديو ليك في 10 دقايق

من جوه فولدر الريبو، شغّل الأوامر دي بالترتيب:

```bash
# 0) اتأكد إن كل حاجة متسطّبة
bash check_environment.sh

# 1) سكريبت من ملف موضوع (محتاج Ollama شغال)
python3 Scripts/01_draft_script.py --topic Scripts/examples/topic_example.txt

# 2) الصوت (مرة واحدة نزّل الصوت العربي)
bash Audio/03_tts_piper.sh --download ar_JO-kareem-medium
bash Audio/03_tts_piper.sh --text examples/narration_example.txt --out output/voice.wav

# 3) الصور
python3 Visuals/02_make_slides.py --text Scripts/examples/slides_example.txt --outdir output/slides --index
python3 Visuals/03_end_card.py --out output/endcard.png

# 4) الترجمة
python3 Audio/01_transcribe.py --audio output/voice.wav --language ar --model small

# 5) الفيديو
bash Video_Automation/01_audio_images_to_video.sh \
     --audio output/voice.wav --images output/slides \
     --srt examples/voice.srt --endcard output/endcard.png \
     --out output/final.mp4
```

النتيجة: `output/final.mp4` عمودي 1080x1920، بكابشن عربي محروق، وكارت نهاية.

> ملاحظة: خطوة 4 بتطلّع `output/voice.srt` من صوتك أنت. في المثال فوق بنستخدم
> `examples/voice.srt` لأنه مراجَع بالإيد، عشان تشوف الشكل النهائي بسرعة.

---

## المتطلبات

**لازم:**
- [FFmpeg](https://ffmpeg.org/download.html) (بيشتغل عليه كل حاجة تقريبًا)
- Python 3.9 أو أحدث

**اختياري، كل واحدة بتفتح مرحلة:**
- `pip install faster-whisper` : تفريغ الصوت
- `pip install piper-tts` : تحويل نص لصوت
- `pip install pillow` : السلايدات وكارت النهاية
- `pip install rembg onnxruntime` : إزالة خلفية
- [Ollama](https://github.com/ollama/ollama) : كتابة السكريبت بموديل محلي

أو مرة واحدة:

```bash
pip install -r Audio/requirements.txt -r Visuals/requirements.txt
```

**خطوط عربي:** نزّل [Noto Naskh Arabic](https://fonts.google.com/noto/specimen/Noto+Naskh+Arabic)
أو أي خط عربي على جهازك. من غيره الكابشن بيطلع مربعات.

---

## الأدوات باختصار

| المرحلة | أهم 3 أدوات | الرخصة |
|---|---|---|
| سكريبت وأفكار | Ollama · llama.cpp · Fabric | MIT · MIT · MIT |
| بحث | SearXNG · Crawl4AI · MarkItDown | AGPL-3.0 · Apache-2.0 · MIT |
| تفريغ صوت | faster-whisper · whisper.cpp · WhisperX | MIT · MIT · BSD-2 |
| صوت بشري | Piper · Chatterbox · Kokoro | GPL-3.0 · MIT · Apache-2.0 |
| تنضيف صوت | FFmpeg (afftdn/loudnorm) · DeepFilterNet · Demucs | LGPL/GPL · Apache-2.0/MIT · MIT |
| صور | ComfyUI · InvokeAI · diffusers | GPL-3.0 · Apache-2.0 · Apache-2.0 |
| إزالة خلفية | rembg · backgroundremover | MIT · MIT |
| مونتاج | FFmpeg · MoviePy · Kdenlive | LGPL/GPL · MIT · GPL-3.0 |

القائمة الكاملة بكل أداة ورخصتها في [`LICENSES.md`](LICENSES.md).
كل فولدر فيه README مفصّل بأدواته.

---

## الملفات المهمة

```
Content-Creation-Infrastructure/
├── README.md                  <- اللي بتقراه دلوقتي
├── LICENSES.md                <- كل أداة ورخصتها
├── check_environment.sh       <- يقولك إيه الناقص على جهازك
├── Scripts/
│   ├── README.md
│   ├── 01_draft_script.py     <- قالب: مسودة سكريبت من موضوع
│   └── examples/topic_example.txt
├── Audio/
│   ├── README.md
│   ├── 01_transcribe.py       <- قالب: تفريغ صوت لترجمة
│   ├── 02_clean_voice.sh      <- قالب: تنضيف الصوت
│   └── 03_tts_piper.sh        <- قالب: نص -> صوت
├── Visuals/
│   ├── README.md
│   ├── 01_remove_background.py<- قالب: إزالة خلفية
│   ├── 02_make_slides.py      <- قالب: سلايدات من نص
│   └── 03_end_card.py         <- قالب: كارت نهاية
├── Video_Automation/
│   ├── README.md
│   ├── 01_audio_images_to_video.sh  <- القالب الرئيسي
│   ├── 02_burn_subtitles.sh
│   └── srt_to_ass.py
└── examples/                  <- ملفات تجريبية تشغّلها على طول
```

---

## مشاكل شائعة وحلولها

| المشكلة | الحل |
|---|---|
| الكابشن بيطلع مربعات `□□□` | مفيش خط عربي على الجهاز. نزّل Noto Naskh Arabic |
| الكابشن ضخم أو بره الشاشة | اتأكد إنك بتستخدم `01_audio_images_to_video.sh` (بيحوّل لـ ASS بالمقاس) |
| `faster-whisper` بيغلط في العربي | جرّب `--model medium`، ونضّف الصوت الأول بـ `02_clean_voice.sh` |
| الصوت بيطلع آلي ومش طبيعي | Piper صوت مجاني بس مش عاطفي. جرّب `--speed 0.95` أو Chatterbox |
| `piper: command not found` | ثبّته بـ `pip install piper-tts`، والسكربت بيدوّر عليه في `~/.local/bin` |
| المونتاج بطيء | زوّد `-preset` لـ `veryfast`، أو قلّل `--fps` لـ 24 |

---

## الرفع على GitHub

الريبو ده جاهز، محتاج بس تعمل الخطوات دي بعد ما توصل حسابك:

```bash
git init
git add .
git commit -m "Initial commit: content creation infrastructure"
git branch -M main
git remote add origin https://github.com/<اسم-حسابك>/Content-Creation-Infrastructure.git
git push -u origin main
```

قبل الرفع، اتأكد إن مفيش ملفات كبيرة داخلة. ملف `.gitignore` جاهز وبيستثني
الفيديوهات والصوت والموديلات تلقائيًا.

---

## الترخيص

الكود اللي في الريبو ده تحت رخصة MIT (شوف [`LICENSE`](LICENSE))، عدّلها أو
امسحها زي ما تحب.

الأدوات اللي بيتكلم عنها الريبو ليها رخص مختلفة، وكلها مفتوحة المصدر. القائمة
الكاملة في [`LICENSES.md`](LICENSES.md). رخص الكود حاجة، ورخص أوزان الموديلات
حاجة تانية، وده موضح في الملف.
