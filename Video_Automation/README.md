# Video_Automation : مرحلة المونتاج والتصدير

المرحلة دي بتحوّل كل اللي عملته (صوت + صور + ترجمة) لفيديو واحد جاهز للنشر.

كل حاجة بـ **FFmpeg**، يعني مجاني، سريع، وبيشتغل على أي جهاز.

## القوالب الجاهزة

| الملف | بيعمل إيه |
|---|---|
| `01_audio_images_to_video.sh` | **القالب الرئيسي**: صوت + صور + ترجمة + كارت نهاية -> فيديو 1080x1920 |
| `02_burn_subtitles.sh` | يحرق ترجمة على فيديو موجود عندك |
| `srt_to_ass.py` | محوّل ترجمة، بيستخدمه القالبين أوتوماتيك (مش لازم تشغله) |

```bash
bash Video_Automation/01_audio_images_to_video.sh \
     --audio output/voice.wav \
     --images output/slides \
     --srt examples/voice.srt \
     --endcard output/endcard.png \
     --out output/final.mp4
```

القالب بيعمل إيه بالظبط:
1. بيكبّر كل صورة ويحرّكها زوم بطيء (شكل Ken Burns) بدل ما تبقى ثابتة.
2. بيوزّع مدة كل صورة على طول الصوت أوتوماتيك.
3. بيلزق الصور مع بعض، وبعدهم كارت النهاية بفيد آوت.
4. بيحوّل الترجمة لـ ASS مظبوط بالمقاس، ويحرقها بخط عربي.
5. بيحط الصوت، ويطلع MP4 بـ H.264 و AAC جاهز للنشر.

## الأدوات: مين بيعمل إيه

### 1. المحرك الأساسي

| الأداة | الرخصة | بتعمل إيه | تتحط فين في الشغل |
|---|---|---|---|
| [FFmpeg](https://github.com/FFmpeg/FFmpeg) | LGPL-2.1+ (البناء الكامل GPL-2.0+) | كل حاجة: قص، دمج، ترجمة، ترميز، تسريع | **العمود الفقري للمشروع كله** |
| [Zulko/moviepy](https://github.com/Zulko/moviepy) | MIT | مونتاج ببايثون بأسلوب سهل القراية | لو عايز كود بدل أوامر |
| [kkroening/ffmpeg-python](https://github.com/kkroening/ffmpeg-python) | Apache-2.0 | غلاف بايثون لأوامر ffmpeg | سكربتات معقدة (آخر تحديث 2024) |

### 2. الترجمة والكابشن

| الأداة | الرخصة | بتعمل إيه | تتحط فين في الشغل |
|---|---|---|---|
| [SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper) | MIT | يولّد الترجمة من الصوت (في فولدر Audio) | قبل الحرق |
| [smacke/ffsubsync](https://github.com/smacke/ffsubsync) | MIT | يزامن ترجمة مع فيديو الصوت بتاعه مش مظبوط | ترجمة جاهزة من مصدر تاني |
| [SubtitleEdit/subtitleedit](https://github.com/SubtitleEdit/subtitleedit) | MIT | محرر ترجمة كامل (ويندوز) | تعديل يدوي بعد التفريغ |

### 3. تحرير ومراجعة (لو محتاج تلمس الفيديو بإيدك)

| الأداة | الرخصة | بتعمل إيه | تتحط فين في الشغل |
|---|---|---|---|
| [mifi/lossless-cut](https://github.com/mifi/lossless-cut) | GPL-2.0 | قص سريع بدون إعادة ترميز | تقطع جزء من فيديو طويل |
| [KDE/kdenlive](https://github.com/KDE/kdenlive) | GPL-3.0 | محرر فيديو كامل مفتوح المصدر | مونتاج متعدد المسارات |
| [mltframework/shotcut](https://github.com/mltframework/shotcut) | GPL-3.0 | محرر أبسط من Kdenlive | مونتاج سريع |
| [blender/blender](https://github.com/blender/blender) | GPL-2.0+ | محرر فيديو (VSE) + موشن جرافيك + 3D | مؤثرات وعناوين متحركة |
| [HandBrake/HandBrake](https://github.com/HandBrake/HandBrake) | GPL-2.0 | ضغط وتحويل بصيغ جاهزة | تصغير حجم الملف |
| [obsproject/obs-studio](https://github.com/obsproject/obs-studio) | GPL-2.0 | تسجيل الشاشة والبث | تصوير شاشة للشرح |

### 4. أدوات مساعدة

| الأداة | الرخصة | بتعمل إيه | تتحط فين في الشغل |
|---|---|---|---|
| [WyattBlue/auto-editor](https://github.com/WyattBlue/auto-editor) | Unlicense | يقص السكتات الصامتة أوتوماتيك | فيديو شرح طويل |
| [yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp) | Unlicense | تنزيل فيديو/صوت من مواقع كتير | تنزيل مصادر بتراجعها |
| [AcademySoftwareFoundation/OpenTimelineIO](https://github.com/AcademySoftwareFoundation/OpenTimelineIO) | Apache-2.0 | صيغة تبادل تايم لاين بين البرامج | لو بتبني نظام مونتاج آلي |

## نصايح عملية

1. **1080x1920 عمودي** هو المقاس اللي بيشتغل على تيك توك وريلز وشورتس.
2. **متحرقش الترجمة قبل ما تراجعها.** أي غلطة في الترجمة بتتحرق في الصورة نفسها.
3. **`-crf 20` جودة كويسة وحجم معقول.** لو عايز أصغر: `-crf 23`.
4. **السكتة اللي في أول الفيديو بتقتل المشاهدة.** ابدأ بالكلام من أول ثانية.

## ملاحظة رخصة مهمة

FFmpeg نفسه LGPL، لكن لو بنيت نسخة بمكونات GPL (زي `x264`) النسخة دي بتبقى
GPL. ده معناه إنك لو بتبيع خدمة مبنية عليه، لازم تراجع الرخصة. للاستخدام
الشخصي والقنوات العادية مفيش أي مشكلة.
