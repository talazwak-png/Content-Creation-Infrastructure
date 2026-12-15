#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
01_draft_script.py
==================
مسودة سكريبت فيديو من ملف موضوع، بموديل لغوي محلي على جهازك (مجاني 100%).

ليه محلي؟ لأن مفيش API keys ولا فلوس ولا بياناتك بتطلع من جهازك.

بيشتغل مع أي برنامج بيقدّم واجهة متوافقة مع OpenAI، زي:
  - Ollama           (الأسهل)   https://github.com/ollama/ollama
  - llama.cpp server (أسرع)     https://github.com/ggml-org/llama.cpp
  - LM Studio, textgen, vLLM ... أي حاجة عندها /v1/chat/completions

الاستخدام:
  # 1) شغّل Ollama في تيرمنال تاني، ونزّل موديل مرة واحدة:
  #    ollama serve
  #    ollama pull qwen2.5:7b
  # 2) شغّل السكربت:
  python3 Scripts/01_draft_script.py --topic Scripts/examples/topic_example.txt

خيارات مفيدة:
  --model qwen2.5:7b        اسم الموديل عندك (أي موديل نزّلته)
  --base-url http://localhost:11434/v1   عنوان السيرفر
  --dry-run                 يطبع البرومبت بس من غير ما يكلّم الموديل (للتجربة)
  --outdir output           مكان الحفظ
"""

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# 1) قراءة ملف الموضوع
# ---------------------------------------------------------------------------
def read_topic(path: Path) -> dict:
    """
    ملف الموضوع نص بسيط بالشكل ده:

        title: عنوان الفيديو
        audience: مين اللي بيتفرج
        duration_seconds: 45
        tone: بسيط وعامي
        points:
        - أول نقطة
        - تاني نقطة
        extra: أي ملاحظات زيادة

    أي سطر بيبدأ بـ # بيتجاهل (تعليق).
    """
    if not path.exists():
        sys.exit(f"[خطأ] ملف الموضوع مش موجود: {path}")

    topic = {"title": "", "audience": "", "duration_seconds": "45",
             "tone": "", "points": [], "extra": ""}
    current_list = None

    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if current_list is not None and line.lstrip().startswith("- "):
            topic[current_list].append(line.lstrip()[2:].strip())
            continue
        current_list = None
        if ":" in line:
            key, value = line.split(":", 1)
            key, value = key.strip().lower(), value.strip()
            if key == "points":
                topic["points"] = []
                current_list = "points"
            elif key in topic:
                topic[key] = value

    if not topic["title"]:
        sys.exit("[خطأ] ملف الموضوع لازم يكون فيه سطر title: على الأقل")
    return topic


# ---------------------------------------------------------------------------
# 2) بناء البرومبت
# ---------------------------------------------------------------------------
def build_prompt(topic: dict) -> str:
    try:
        seconds = int(str(topic["duration_seconds"]).split()[0])
    except (ValueError, IndexError):
        seconds = 45
    # متوسط سرعة الكلام العربي في الفيديو القصير: حوالي 2.3 كلمة في الثانية
    target_words = max(30, int(seconds * 2.3))

    points = "\n".join(f"- {p}" for p in topic["points"]) or "- (مفيش نقاط محددة، اختار إنت)"

    return f"""إنت كاتب سكريبتات محترف لفيديوهات قصيرة (ريلز / تيك توك / شورتس).

الموضوع: {topic['title']}
الجمهور: {topic['audience'] or 'جمهور عام'}
النبرة: {topic['tone'] or 'بسيط وواضح'}
المدة المستهدفة: {seconds} ثانية (حوالي {target_words} كلمة)
نقاط لازم تتغطى:
{points}
ملاحظات إضافية: {topic['extra'] or 'مفيش'}

اكتب السكريبت باللهجة اللي طلبتها في النبرة. قواعد مهمة:
1. أول 3 ثواني لازم يكون فيها هوك قوي يخلّي الواحد مايكمّلش سكرول.
2. جمل قصيرة، كل جملة سطر لوحدها، من غير كلام فلسفي.
3. مفيش مقدمات زي "أهلاً بيكم في فيديو جديد".
4. في الآخر دعوة واحدة واضحة (متابعة أو تعليق أو لينك).
5. التزم بعدد الكلمات تقريبًا، ما تزيدش كتير.

رجّع الإجابة بالشكل ده بالحرف، من غير أي كلام زيادة قبل أو بعد:

<<<SCRIPT>>>
(هنا النص اللي هيتقال بالصوت، سطر لكل جملة، بدون عناوين ولا رموز ولا أقواس)
<<<END>>>

<<<SHOTS>>>
(هنا من 4 لـ 8 اقتراحات لصور أو لقطات، سطر لكل لقطة، تخدم الجملة اللي جانبها)
<<<END>>>
"""


# ---------------------------------------------------------------------------
# 3) نداء الموديل المحلي
# ---------------------------------------------------------------------------
def call_model(prompt: str, base_url: str, model: str, temperature: float,
               timeout: int = 600) -> str:
    url = base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "إنت مساعد كتابة سكريبتات فيديو. بتكتب بالعربي وبترد بالصيغة المطلوبة بالحرف."},
            {"role": "user", "content": prompt},
        ],
        "temperature": temperature,
        "stream": False,
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        sys.exit(
            "\n[خطأ] مش قادر أوصل للموديل المحلي على: " + url + "\n"
            "  السبب: " + str(exc) + "\n\n"
            "  تأكد إن السيرفر شغال:\n"
            "    ollama serve            (في تيرمنال تاني، وسيبه مفتوح)\n"
            "    ollama pull qwen2.5:7b  (مرة واحدة بس)\n\n"
            "  أو جرّب تشوف البرومبت من غير موديل:  --dry-run\n"
        )
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")[:500]
        sys.exit(f"\n[خطأ] السيرفر رد بخطأ {exc.code}:\n{body}\n"
                 "  غالبًا اسم الموديل غلط. شوف: ollama list\n")
    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError):
        sys.exit("[خطأ] رد السيرفر مش مفهوم:\n" + json.dumps(data, ensure_ascii=False)[:500])


# ---------------------------------------------------------------------------
# 4) تفكيك رد الموديل
# ---------------------------------------------------------------------------
def split_sections(text: str):
    """بيطلّع (نص السكريبت، اقتراحات اللقطات) من بين العلامات."""
    def grab(tag):
        m = re.search(r"<<<" + tag + r">>>(.*?)<<<END>>>", text, re.S)
        return m.group(1).strip() if m else ""

    script = grab("SCRIPT")
    shots = grab("SHOTS")
    if not script:  # الموديل مالتزمش بالصيغة: ناخد الرد كله كسكريبت
        script = re.sub(r"<<<[A-Z]+>>>|<<<END>>>", "", text).strip()
        print("[تنبيه] الموديل مالتزمش بالعلامات، خدت الرد كله كسكريبت. راجعه بنفسك.")
    return script, shots


def clean_lines(text: str) -> str:
    """يشيل العناوين والرموز ويسيب جمل تتقال بالصوت بس."""
    out = []
    for line in text.splitlines():
        s = line.strip().strip("-*•").strip()
        if not s or s.startswith("#"):
            continue
        s = re.sub(r"^\**\s*(HOOK|BODY|CTA|الهوك|المقدمة|الخاتمة)\s*\**\s*:?\s*", "", s, flags=re.I)
        s = s.strip("*_` ")
        if s:
            out.append(s)
    return "\n".join(out)


# ---------------------------------------------------------------------------
# 5) التشغيل
# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="مسودة سكريبت فيديو من ملف موضوع، بموديل محلي مجاني.")
    ap.add_argument("--topic", required=True, help="مسار ملف الموضوع (txt)")
    ap.add_argument("--model", default=os.environ.get("LOCAL_LLM_MODEL", "qwen2.5:7b"),
                    help="اسم الموديل عندك (افتراضي: qwen2.5:7b)")
    ap.add_argument("--base-url", default=os.environ.get("LOCAL_LLM_URL", "http://localhost:11434/v1"),
                    help="عنوان السيرفر المتوافق مع OpenAI")
    ap.add_argument("--temperature", type=float, default=0.8, help="درجة الإبداع 0 لـ 1.5")
    ap.add_argument("--outdir", default="output", help="فولدر الحفظ")
    ap.add_argument("--dry-run", action="store_true", help="اطبع البرومبت بس من غير موديل")
    args = ap.parse_args()

    topic = read_topic(Path(args.topic))
    prompt = build_prompt(topic)

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^\w\u0600-\u06FF]+", "_", topic["title"])[:50].strip("_") or "draft"
    stamp = datetime.now().strftime("%Y%m%d-%H%M")

    if args.dry_run:
        p = outdir / f"prompt_{slug}.txt"
        p.write_text(prompt, encoding="utf-8")
        print(prompt)
        print(f"\n[تمام] البرومبت اتحفظ في: {p}")
        print("[ملاحظة] ده --dry-run، مفيش موديل اتكلم.")
        return

    print(f"[1/3] بكلّم الموديل المحلي: {args.model} على {args.base_url} ...")
    raw = call_model(prompt, args.base_url, args.model, args.temperature)

    script, shots = split_sections(raw)
    narration = clean_lines(script)

    md = outdir / f"draft_{slug}_{stamp}.md"
    md.write_text(
        f"# {topic['title']}\n\n"
        f"- الجمهور: {topic['audience'] or '-'}\n"
        f"- المدة المستهدفة: {topic['duration_seconds']} ثانية\n"
        f"- النبرة: {topic['tone'] or '-'}\n"
        f"- الموديل: {args.model}\n"
        f"- التاريخ: {datetime.now():%Y-%m-%d %H:%M}\n\n"
        f"## النص اللي هيتقال\n\n{narration}\n\n"
        f"## اقتراحات اللقطات\n\n{shots or '(الموديل مرجّعش لقطات)'}\n\n"
        f"---\n\n<details><summary>رد الموديل الخام</summary>\n\n```\n{raw}\n```\n\n</details>\n",
        encoding="utf-8",
    )

    txt = outdir / f"narration_{slug}_{stamp}.txt"
    txt.write_text(narration + "\n", encoding="utf-8")

    words = len(narration.split())
    print(f"[2/3] النص جاهز: {words} كلمة (حوالي {words/2.3:.0f} ثانية كلام)")
    print(f"[3/3] اتحفظ:\n  {md}\n  {txt}")
    print("\nالخطوة اللي بعدها: حوّل ملف الـ narration ده لصوت:")
    print(f"  bash Audio/03_tts_piper.sh --text {txt} --out output/voice.wav")


if __name__ == "__main__":
    main()
