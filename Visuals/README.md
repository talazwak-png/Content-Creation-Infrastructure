# Visuals : مرحلة الصور

المرحلة دي فيها كل حاجة بتتشاف: **توليد صور، إزالة خلفية، سلايدات نص، كارت نهاية**.

## القوالب الجاهزة

| الملف | بيعمل إيه | محتاج إيه |
|---|---|---|
| `01_remove_background.py` | يشيل خلفية صورة ويسيبها شفافة PNG | `pip install rembg onnxruntime` |
| `02_make_slides.py` | سلايدات 1080x1920 من ملف نص، بخط عربي | `pip install pillow` |
| `03_end_card.py` | كارت نهاية عمودي (عنوان + زر + لوجو اختياري) | `pip install pillow` |

```bash
pip install -r Visuals/requirements.txt

python3 Visuals/02_make_slides.py --text Scripts/examples/slides_example.txt --outdir output/slides --index
python3 Visuals/03_end_card.py --out output/endcard.png --title "لو عجبك الفيديو" --cta "تابعني"
python3 Visuals/01_remove_background.py --image photo.jpg --bg blur
```

## الأدوات: مين بيعمل إيه

### 1. توليد الصور بالذكاء الاصطناعي

| الأداة | الرخصة | بتعمل إيه | تتحط فين في الشغل |
|---|---|---|---|
| [Comfy-Org/ComfyUI](https://github.com/Comfy-Org/ComfyUI) | GPL-3.0 | أقوى واجهة لتوليد الصور والفيديو، عقد متصلة ببعض | **الاختيار الأول** لو جهازك يقدر |
| [AUTOMATIC1111/stable-diffusion-webui](https://github.com/AUTOMATIC1111/stable-diffusion-webui) | AGPL-3.0 | الواجهة الكلاسيكية المشهورة | بداية سهلة |
| [invoke-ai/InvokeAI](https://github.com/invoke-ai/InvokeAI) | Apache-2.0 | واجهة أنضف وإدارة أفضل للمشاريع | شغل إنتاجي منظم |
| [huggingface/diffusers](https://github.com/huggingface/diffusers) | Apache-2.0 | مكتبة بايثون لتشغيل موديلات الصور | لو بتكتب سكربت بنفسك |
| [black-forest-labs/flux](https://github.com/black-forest-labs/flux) | Apache-2.0 (الكود) | موديل صور حديث وجودة عالية | ⚠️ أوزان `flux-dev` غير تجارية، و`schnell` رخصتها Apache-2.0 |

### 2. إزالة الخلفية والتنقية

| الأداة | الرخصة | بتعمل إيه | تتحط فين في الشغل |
|---|---|---|---|
| [danielgatis/rembg](https://github.com/danielgatis/rembg) | MIT | يشيل خلفية الصورة أوفلاين | **ده اللي القالب بيستخدمه** |
| [nadermx/backgroundremover](https://github.com/nadermx/backgroundremover) | MIT | إزالة خلفية للصور وكمان للفيديو | فيديو محتاج خلفية شفافة |
| [Sanster/IOPaint](https://github.com/Sanster/IOPaint) | Apache-2.0 | يمسح أي عنصر من الصورة ويصلّح مكانه | ⚠️ المستودع متوقف (archived) من 2025 |

### 3. تكبير وتحسين الصور

| الأداة | الرخصة | بتعمل إيه | تتحط فين في الشغل |
|---|---|---|---|
| [xinntao/Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) | BSD-3-Clause | يكبّر الصورة ويحسّن تفاصيلها | صورة صغيرة عايزها 1080 |
| [upscayl/upscayl](https://github.com/upscayl/upscayl) | AGPL-3.0 | نفس الفكرة بواجهة رسومية | لو مش بتحب التيرمنال |

### 4. معالجة الصور بالكود

| الأداة | الرخصة | بتعمل إيه | تتحط فين في الشغل |
|---|---|---|---|
| [python-pillow/Pillow](https://github.com/python-pillow/Pillow) | MIT-CMU | مكتبة الصور الأساسية في بايثون | **السلايدات وكارت النهاية** |
| [ImageMagick/ImageMagick](https://github.com/ImageMagick/ImageMagick) | ImageMagick License | تعديل ودفعات صور من التيرمنال | تحويل وتصغير مئات الصور |
| [opencv/opencv](https://github.com/opencv/opencv) | Apache-2.0 | معالجة صور وفيديو متقدمة | قص، تتبع، تحليل |
| [notofonts](https://github.com/notofonts/notofonts.github.io) | SIL OFL 1.1 (الخطوط) | خطوط عربي مجانية (Noto Naskh / Sans / Kufi) | **خطوط الكابشن والسلايدات** |

## نصايح عملية

1. **سلايدات نصوص أسرع وأوضح من صور AI في المحتوى التعليمي.** الناس بتقرا أسرع
   من ما بتفهم صورة غامضة.
2. **خلي كل صورة تخدم جملة.** لو الصورة مش بتشرح حاجة، شيلها.
3. **إزالة الخلفية بتخلي الدمج أنضف.** شخصية على خلفية بلون واحد = هالة حوّلها
   لصورة مقصوصة.
4. **خط عربي كامل.** خطوط Noto العربية مش فيها حروف لاتينية ولا رموز زي `= / %`.
   لو النص فيه إنجليزي أو رموز، نزّل خط Cairo أو IBM Plex Sans Arabic (مجانيين)
   واستخدمه بـ `--font`.
