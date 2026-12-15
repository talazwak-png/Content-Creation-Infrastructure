# LICENSES : كل أداة ورخصتها

الملف ده بيوثّق كل أداة مذكورة في الريبو: الرخصة، والرابط، وأي ملاحظة مهمة.

**تاريخ التحقق:** 16 ديسمبر 2026. الرخص اتقرأت من بيانات كل مستودع على GitHub
وقت التحقق. الرخص بتتغير، فلو هتعتمد على أداة في شغل تجاري، راجع ملف الرخصة
في المستودع نفسه قبل ما تكمّل.

**ملاحظة مهمة:** رخصة الكود حاجة، ورخصة **أوزان الموديل** حاجة تانية. في أدوات
كتير (زي Coqui XTTS و FLUX) الكود مفتوح لكن الأوزان ليها رخصة تمنع الاستخدام
التجاري. الحالات دي متوضحة تحت بعلامة ⚠️.

---

## 1. الأفكار والبحث والكتابة (Scripts)

| الأداة | الرخصة | الرابط | ملاحظة |
|---|---|---|---|
| Ollama | MIT | https://github.com/ollama/ollama | بيشغّل موديلات LLM محليًا |
| llama.cpp | MIT | https://github.com/ggml-org/llama.cpp | استنتاج LLM بـ C/C++ |
| textgen (oobabooga) | AGPL-3.0 | https://github.com/oobabooga/textgen | واجهة للموديلات المحلية |
| Fabric | MIT | https://github.com/danielmiessler/Fabric | مكتبة برومبتات |
| STORM | MIT | https://github.com/stanford-oval/storm | بحث آلي وكتابة مسودة |
| SearXNG | AGPL-3.0 | https://github.com/searxng/searxng | محرك بحث ذاتي |
| Crawl4AI | Apache-2.0 | https://github.com/unclecode/crawl4ai | كشط صفحات الويب |
| MarkItDown | MIT | https://github.com/microsoft/markitdown | مستندات -> Markdown |
| Transformers | Apache-2.0 | https://github.com/huggingface/transformers | تشغيل الموديلات ببايثون |

**رخص الموديلات المقترحة:** Qwen2.5 (Apache-2.0) · Mistral / Mistral-Nemo
(Apache-2.0) · Llama 3.1 (Llama 3.1 Community License، ليها شروط) · Gemma
(Gemma Terms of Use). لو محتاج مرونة تجارية، فضّل Apache-2.0.

---

## 2. الصوت (Audio)

### تفريغ الصوت

| الأداة | الرخصة | الرابط | ملاحظة |
|---|---|---|---|
| Whisper | MIT | https://github.com/openai/whisper | النموذج الأصلي |
| faster-whisper | MIT | https://github.com/SYSTRAN/faster-whisper | **المستخدم في القوالب** |
| whisper.cpp | MIT | https://github.com/ggml-org/whisper.cpp | نسخة C++ |
| WhisperX | BSD-2-Clause | https://github.com/m-bain/whisperX | توقيت كلمات + تحديد المتكلمين |
| stable-ts | MIT | https://github.com/jianfch/stable-ts | ⚠️ متوقف (archived) 2026 |

### تحويل النص لصوت

| الأداة | الرخصة | الرابط | ملاحظة |
|---|---|---|---|
| Piper (piper1-gpl) | GPL-3.0 | https://github.com/OHF-Voice/piper1-gpl | **المستخدم في القوالب**، فيه أصوات عربي |
| Piper (النسخة القديمة) | MIT | https://github.com/rhasspy/piper | ⚠️ متوقف، الأصوات لسه متاحة |
| Chatterbox | MIT | https://github.com/resemble-ai/chatterbox | TTS متعدد اللغات + clone |
| Kokoro | Apache-2.0 | https://github.com/hexgrad/kokoro | خفيف، إنجليزي أساسًا |
| F5-TTS | MIT | https://github.com/SWivid/F5-TTS | تقليد صوت من عيّنة |
| Coqui TTS (idiap fork) | MPL-2.0 | https://github.com/idiap/coqui-ai-TTS | نسخة متجددة |
| Coqui TTS (الأصلي) | MPL-2.0 | https://github.com/coqui-ai/TTS | ⚠️ أوزان XTTS v2 تحت رخصة CPML: غير تجاري |
| eSpeak NG | GPL-3.0 | https://github.com/espeak-ng/espeak-ng | صوت آلي بسيط |

### تنضيف ومعالجة الصوت

| الأداة | الرخصة | الرابط | ملاحظة |
|---|---|---|---|
| FFmpeg | LGPL-2.1+ (والبناء الكامل GPL-2.0+) | https://github.com/FFmpeg/FFmpeg | **المحرك الأساسي** |
| Demucs (facebookresearch) | MIT | https://github.com/facebookresearch/demucs | ⚠️ متوقف، استخدم الـ fork |
| Demucs (adefossez) | MIT | https://github.com/adefossez/demucs | النسخة النشطة |
| DeepFilterNet | Apache-2.0 أو MIT (مزدوجة) | https://github.com/Rikorose/DeepFilterNet | إزالة ضوضاء الكلام |
| RNNoise | BSD-3-Clause | https://github.com/xiph/rnnoise | إزالة ضوضاء سريعة |
| noisereduce | MIT | https://github.com/timsainb/noisereduce | إزالة ضوضاء ببايثون |
| auto-editor | Unlicense | https://github.com/WyattBlue/auto-editor | قص السكتات |

---

## 3. الصور (Visuals)

### توليد الصور

| الأداة | الرخصة | الرابط | ملاحظة |
|---|---|---|---|
| ComfyUI | GPL-3.0 | https://github.com/Comfy-Org/ComfyUI | واجهة عقد للصور والفيديو |
| Stable Diffusion WebUI | AGPL-3.0 | https://github.com/AUTOMATIC1111/stable-diffusion-webui | الواجهة الكلاسيكية |
| InvokeAI | Apache-2.0 | https://github.com/invoke-ai/InvokeAI | واجهة إنتاجية |
| diffusers | Apache-2.0 | https://github.com/huggingface/diffusers | مكتبة بايثون |
| FLUX.1 | Apache-2.0 (الكود) | https://github.com/black-forest-labs/flux | ⚠️ `flux-dev` أوزانها غير تجارية، `flux-schnell` Apache-2.0 |

### إزالة الخلفية والتنقية

| الأداة | الرخصة | الرابط | ملاحظة |
|---|---|---|---|
| rembg | MIT | https://github.com/danielgatis/rembg | **المستخدم في القوالب** |
| backgroundremover | MIT | https://github.com/nadermx/backgroundremover | صور + فيديو |
| IOPaint | Apache-2.0 | https://github.com/Sanster/IOPaint | ⚠️ متوقف (archived) 2025 |

### تكبير ومعالجة الصور

| الأداة | الرخصة | الرابط | ملاحظة |
|---|---|---|---|
| Real-ESRGAN | BSD-3-Clause | https://github.com/xinntao/Real-ESRGAN | تكبير الصور |
| Upscayl | AGPL-3.0 | https://github.com/upscayl/upscayl | تكبير بواجهة |
| Pillow | MIT-CMU (HPND) | https://github.com/python-pillow/Pillow | **المستخدم في القوالب** |
| ImageMagick | ImageMagick License (متوافقة مع Apache-2.0) | https://github.com/ImageMagick/ImageMagick | دفعات صور |
| OpenCV | Apache-2.0 | https://github.com/opencv/opencv | معالجة صور وفيديو |
| Noto Fonts | SIL OFL 1.1 (الخطوط) | https://github.com/notofonts/notofonts.github.io | خطوط عربي مجانية |

---

## 4. المونتاج والتصدير (Video_Automation)

| الأداة | الرخصة | الرابط | ملاحظة |
|---|---|---|---|
| FFmpeg | LGPL-2.1+ / GPL-2.0+ | https://github.com/FFmpeg/FFmpeg | **المحرك الأساسي** |
| MoviePy | MIT | https://github.com/Zulko/moviepy | مونتاج ببايثون |
| ffmpeg-python | Apache-2.0 | https://github.com/kkroening/ffmpeg-python | غلاف بايثون |
| ffsubsync | MIT | https://github.com/smacke/ffsubsync | مزامنة ترجمة |
| Subtitle Edit | MIT | https://github.com/SubtitleEdit/subtitleedit | محرر ترجمة |
| LosslessCut | GPL-2.0 | https://github.com/mifi/lossless-cut | قص بدون إعادة ترميز |
| Kdenlive | GPL-3.0 | https://github.com/KDE/kdenlive | محرر فيديو كامل |
| Shotcut | GPL-3.0 | https://github.com/mltframework/shotcut | محرر فيديو |
| Blender | GPL-2.0+ | https://github.com/blender/blender | مونتاج + 3D + موشن |
| HandBrake | GPL-2.0 | https://github.com/HandBrake/HandBrake | ضغط وتحويل |
| OBS Studio | GPL-2.0 | https://github.com/obsproject/obs-studio | تسجيل وبث |
| yt-dlp | Unlicense | https://github.com/yt-dlp/yt-dlp | تنزيل فيديو |
| OpenTimelineIO | Apache-2.0 | https://github.com/AcademySoftwareFoundation/OpenTimelineIO | تبادل تايم لاين |

---

## أدوات مستبعدة وليه

| الأداة | السبب |
|---|---|
| Remotion | رخصته (Remotion License) مش مفتوحة المصدر: مجاني للأفراد والشركات الصغيرة بس |
| Wav2Lip | رخصة بحثية غير تجارية |
| MMS-TTS (Meta) | أوزان الموديل تحت CC-BY-NC 4.0 (غير تجاري) |
| LatentSync / LivePortrait | تعتمد على مكونات بأوزان غير تجارية (InsightFace) |

الريبو ده بيحط **المفتوح المصدر فعلًا** بس، ومفيش حاجة محتاجة فلوس أو مفتاح API.

---

## يعني إيه AGPL أو GPL بالنسبة ليك؟

- **MIT / Apache-2.0 / BSD** : استخدمها زي ما تحب، حتى في شغل تجاري، بس حافظ على
  حقوق النشر في الملفات.
- **LGPL** : تقدر تستخدمها في برنامجك حتى لو مقفول، بشرط متعدّلش مكتبتها نفسها.
- **GPL / AGPL** : لو عدّلت فيها أو بنيت عليها ووزّعت، لازم تنشر الكود بتاعك برضه.
  **استخدامها في الإنتاج الشخصي أو فيديو على قناتك مش توزيع، فمفيش مشكلة.**

الأغلبية الساحقة من الأدوات دي بتستخدمها كأداة (زي ما بتستخدم متصفح)، مش بتوزّعها،
فمفيش أي التزام عليك.
