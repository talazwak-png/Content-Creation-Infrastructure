# Audio : مرحلة الصوت

المرحلة دي فيها تلات حاجات: **صوت بشري من نص (TTS)، تنضيف الصوت، وتفريغ الصوت لترجمة**.

كلها شغالة على جهازك، أوفلاين، مجانًا.

## القوالب الجاهزة

| الملف | بيعمل إيه | محتاج إيه |
|---|---|---|
| `03_tts_piper.sh` | نص -> صوت بشري (فيه أصوات عربي) | `pip install piper-tts` |
| `02_clean_voice.sh` | يشيل الضجة ويظبط المستوى على -16 LUFS | ffmpeg بس |
| `01_transcribe.py` | صوت/فيديو -> SRT + TXT + VTT بوقت لكل جملة | `pip install faster-whisper` |

```bash
pip install -r Audio/requirements.txt

# 1) نزّل صوت عربي مرة واحدة (60 ميجا)
bash Audio/03_tts_piper.sh --download ar_JO-kareem-medium

# 2) نص -> صوت
bash Audio/03_tts_piper.sh --text output/narration.txt --out output/voice.wav

# 3) تنضيف
bash Audio/02_clean_voice.sh --in output/voice.wav --out output/voice_clean.wav

# 4) تفريغ للترجمة
python3 Audio/01_transcribe.py --audio output/voice_clean.wav --language ar --model small
```

## الأدوات: مين بيعمل إيه

### 1. تفريغ الصوت (Speech to Text)

| الأداة | الرخصة | بتعمل إيه | تتحط فين في الشغل |
|---|---|---|---|
| [openai/whisper](https://github.com/openai/whisper) | MIT | النموذج الأصلي، دقة عالية | المرجع، لو مش محتاج سرعة |
| [SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper) | MIT | نفس الدقة أسرع بكتير على CPU | **ده اللي القالب بيستخدمه** |
| [ggml-org/whisper.cpp](https://github.com/ggml-org/whisper.cpp) | MIT | نسخة C++ تشتغل على أي جهاز بدون بايثون | لو بايثون مش متسطّب عندك |
| [m-bain/whisperX](https://github.com/m-bain/whisperX) | BSD-2-Clause | تفريغ + توقيت لكل كلمة + تحديد مين بيتكلم | فيديو فيه أكتر من متكلم |
| [jianfch/stable-ts](https://github.com/jianfch/stable-ts) | MIT | توقيت أدق للكلمات | ⚠️ المستودع متوقف (archived) من 2026، استخدم whisperX |

### 2. تحويل النص لصوت (Text to Speech)

| الأداة | الرخصة | بتعمل إيه | تتحط فين في الشغل |
|---|---|---|---|
| [OHF-Voice/piper1-gpl](https://github.com/OHF-Voice/piper1-gpl) | GPL-3.0 | TTS سريع وخفيف على CPU، فيه أصوات عربي (`ar_JO`) | **ده اللي القالب بيستخدمه** |
| [rhasspy/piper](https://github.com/rhasspy/piper) | MIT | النسخة القديمة، الأصوات نفسها لسه شغالة | ⚠️ متوقف (archived)، الأصوات بس |
| [resemble-ai/chatterbox](https://github.com/resemble-ai/chatterbox) | MIT | TTS متعدد اللغات + تقليد صوت | لو عايز جودة أعلى (أبطأ) |
| [hexgrad/kokoro](https://github.com/hexgrad/kokoro) | Apache-2.0 | جودة عالية جدًا وحجم صغير، إنجليزي أساسًا | محتوى إنجليزي |
| [SWivid/F5-TTS](https://github.com/SWivid/F5-TTS) | MIT | تقليد صوت من عيّنة قصيرة | بصمة صوتية لقناتك |
| [idiap/coqui-ai-TTS](https://github.com/idiap/coqui-ai-TTS) | MPL-2.0 | نسخة متجددة من Coqui TTS (فيه XTTS) | متعدد اللغات + clone |
| [coqui-ai/TTS](https://github.com/coqui-ai/TTS) | MPL-2.0 | الأصلي، آخر تحديث 2024 | ⚠️ أوزان XTTS تحت رخصة CPML (مش للاستخدام التجاري) |
| [espeak-ng/espeak-ng](https://github.com/espeak-ng/espeak-ng) | GPL-3.0 | صوت آلي بدائي جدًا | للتجارب السريعة بس |

### 3. تنضيف الصوت ومعالجته

| الأداة | الرخصة | بتعمل إيه | تتحط فين في الشغل |
|---|---|---|---|
| [FFmpeg](https://github.com/FFmpeg/FFmpeg) | LGPL-2.1+ | `afftdn` و `loudnorm` و `silenceremove` | **ده اللي `02_clean_voice.sh` بيستخدمه** |
| [facebookresearch/demucs](https://github.com/facebookresearch/demucs) | MIT | يفصل الكلام عن الموسيقى | ⚠️ متوقف، استخدم النسخة النشطة تحت |
| [adefossez/demucs](https://github.com/adefossez/demucs) | MIT | نفس الفكرة، متحدثة | تشيل المزيكا من مقطع |
| [Rikorose/DeepFilterNet](https://github.com/Rikorose/DeepFilterNet) | Apache-2.0 أو MIT | إزالة ضوضاء الكلام بجودة عالية | تسجيل فيه مروحة/شارع |
| [xiph/rnnoise](https://github.com/xiph/rnnoise) | BSD-3-Clause | إزالة ضوضاء خفيفة وسريعة | مكالمات وتسجيلات |
| [timsainb/noisereduce](https://github.com/timsainb/noisereduce) | MIT | إزالة ضوضاء ببايثون، بسيطة | سكربتات سريعة |
| [WyattBlue/auto-editor](https://github.com/WyattBlue/auto-editor) | Unlicense | يقص السكتات الصامتة أوتوماتيك | يخلي الفيديو أسرع |

## نصايح عملية

1. **الصوت أهم من الصورة.** الناس بتسامح صورة عادية، ومش بتسامح صوت وحش.
2. **دايمًا نضّف الصوت قبل التفريغ.** الضجة بتخلي Whisper يغلط.
3. **العربي محتاج موديل أكبر.** لو النتيجة فيها أخطاء، جرّب `--model medium`.
4. **صوت Piper مجاني بس مش عاطفي.** لو محتاج إحساس، سجّل صوتك أنت (أحسن حل)
   أو جرّب Chatterbox.
