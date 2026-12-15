# examples : ملفات تجريبية تشغّلها على طول

الفولدر ده فيه مدخلات حقيقية استخدمناها لاختبار القوالب، عشان تقدر تشغّل خط
الإنتاج كامل من غير ما تجهّز حاجة بنفسك.

| الملف | إيه ده |
|---|---|
| `narration_example.txt` | نص سكريبت قصير بالعامية (84 كلمة، حوالي 54 ثانية كلام) |
| `voice.srt` | ترجمة النص ده بوقتها، جاهزة للحرق |
| `voice_example.wav` | الصوت اللي اتعمل من النص بـ Piper (صوت `ar_JO-kareem-low`) |
| `sample_video.mp4` | الفيديو النهائي اللي طلع من القوالب (56 ثانية، 1080x1920) |

## اللي اتعمل فعلًا في التجربة دي

1. **الصوت:** `Audio/03_tts_piper.sh` حوّل `narration_example.txt` لـ 54 ثانية صوت.
2. **السلايدات:** `Visuals/02_make_slides.py` ولّد 6 سلايدات من
   `Scripts/examples/slides_example.txt`.
3. **كارت النهاية:** `Visuals/03_end_card.py` ولّد `endcard.png`.
4. **الترجمة:** `Audio/01_transcribe.py` (موديل `small`) فرّغ الصوت وطلع SRT.
5. **الفيديو:** `Video_Automation/01_audio_images_to_video.sh` جمع كل ده في MP4.

## ملاحظة أمانة عن الترجمة

ملف `voice.srt` **مش** الخرج الخام من Whisper. الخرج الخام بيطلع في
`output/voice.srt` لما تشغّل القالب بنفسك، وكان فيه أخطاء في كلمات
(زي "صرير" بدل "صغير"، و"مشحاطه" بدل "مش حاطه").

السبب إن الصوت synthetic من Piper بجودة `low`، وموديل `small` على عربي عامي
مش أقوى حاجة. عشان كده الترجمة اللي في `voice.srt` اتراجعت بالإيد واتصلحت
عشان الفيديو يطلع بشكل محترم.

**في الشغل الحقيقي:**
- سجّل صوتك أنت (أحسن حل بفرق كبير)
- استخدم `--model medium` أو `large-v3`
- نضّف الصوت قبل التفريغ بـ `Audio/02_clean_voice.sh`
- راجع الترجمة قبل الحرق، لأن أي غلطة بتتحرق في الصورة

## جرّب بنفسك

```bash
python3 Visuals/02_make_slides.py --text Scripts/examples/slides_example.txt --outdir output/slides --index
python3 Visuals/03_end_card.py --out output/endcard.png

bash Video_Automation/01_audio_images_to_video.sh \
     --audio examples/voice_example.wav \
     --images output/slides \
     --srt examples/voice.srt \
     --endcard output/endcard.png \
     --out output/try.mp4
```
