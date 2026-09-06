# -*- coding: utf-8 -*-
"""
src/query_normalizer.py
=======================
Multilingual query normalization for the Sepsis RAG (SSC 2026).

Every physician query — typed or transcribed by Whisper; English, Modern
Standard Arabic, Gulf/Levantine dialect, Arabic in Latin letters ("sukari",
"dawa"), or code-switched — passes through normalize_query() BEFORE retrieval.

Design
------
* Retrieval language is always English. This matches the chunk text, the
  chunk keywords, and the all-MiniLM-L6-v2 embedding model, so BOTH hybrid
  paths (semantic + keyword) work for every input language.
* The original query is preserved verbatim and returned next to the rewrite,
  so the UI can show the physician exactly what will be searched.
* Numbers, units, drug names and comparison intent are copied, never
  invented. Eastern Arabic digits are converted to Western digits first,
  and a post-check flags any number that went missing in the rewrite.
* Verification intent is preserved ("is this dose appropriate?" stays a
  verification question, not a definition question).
* If the model call fails, a glossary substitution keeps the keyword path
  alive and the result is flagged used_fallback=True so the UI can warn.

Windows
-------
File is UTF-8. stdout is reconfigured to UTF-8 so Arabic prints correctly
in the console. Any log file you write with these objects must be opened
with encoding="utf-8".
"""
from __future__ import annotations

import json
import re
import sys
from dataclasses import asdict, dataclass, field

import anthropic

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:  # very old Python
        pass

# Small and fast for a rewrite task; generation stays on Sonnet in rag_pipeline.py
NORMALIZER_MODEL = "claude-haiku-4-5-20251001"

# ---------------------------------------------------------------------------
# Pre-cleaning (no model involved)
# ---------------------------------------------------------------------------
_ARABIC_RE = re.compile(r"[\u0621-\u064A]")
_LATIN_RE = re.compile(r"[A-Za-z]")
# harakat, Quranic marks, superscript alef, tatweel — none carry meaning here
_TASHKEEL_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")
_DIGIT_MAP = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
_NUMBER_RE = re.compile(r"\d+(?:[.,]\d+)?")


def preclean(text: str) -> str:
    """Western digits, no diacritics, ASCII punctuation, single spaces."""
    text = text.translate(_DIGIT_MAP)
    text = _TASHKEEL_RE.sub("", text)
    text = text.replace("،", ",").replace("؟", "?").replace("٫", ".")
    return re.sub(r"\s+", " ", text).strip()


def detect_script(text: str) -> str:
    """'ar', 'en' or 'mixed' based on characters only (cheap, no model)."""
    has_ar = bool(_ARABIC_RE.search(text))
    has_lat = bool(_LATIN_RE.search(text))
    if has_ar and has_lat:
        return "mixed"
    return "ar" if has_ar else "en"


def _numbers(text: str) -> set[str]:
    return {n.replace(",", ".") for n in _NUMBER_RE.findall(text)}


# ---------------------------------------------------------------------------
# Glossary: canonical English term -> Arabic (MSA / Gulf / Levantine),
# transliterations, and ICU slang. Used in the model prompt AND as the
# no-network fallback. Grow it from the real query log, not from guesses.
# ---------------------------------------------------------------------------
GLOSSARY: dict[str, tuple[str, ...]] = {
    # conditions
    "sepsis": ("إنتان", "انتان", "تسمم الدم", "تعفن الدم", "سبسس", "سيبسس"),
    "septic shock": ("صدمة إنتانية", "صدمة انتانية", "شوك إنتاني", "شوك", "صدمة"),
    "pediatric": ("طفل", "أطفال", "اطفال", "ياهل", "يهال", "الصغار"),
    "patient": ("مريض", "مريضة", "المريض", "المريضة"),
    # glucose / insulin
    "glucose": ("جلوكوز", "غلوكوز", "سكر الدم", "سكري الدم", "سكر", "سكري", "سكّر",
                "sukar", "sukkar", "sukari", "sukkari"),
    "insulin": ("إنسولين", "أنسولين", "انسولين"),
    # hemodynamics
    "mean arterial pressure": ("ضغط الدم", "الضغط واطي", "الضغط نازل", "ضغط", "الضغط", "ماب"),
    "norepinephrine": ("نورأدرينالين", "نورادرينالين", "نورإبي", "نورابي", "ليفوفيد", "نور"),
    "vasopressin": ("فازوبريسين", "فازو"),
    "epinephrine": ("أدرينالين", "ادرينالين", "إبي"),
    "dobutamine": ("دوبوتامين",),
    "vasopressor": ("رافعات الضغط", "قابضات الأوعية", "فازوبريسور", "بريسور", "بريسورز"),
    # fluids
    "crystalloid": ("محاليل", "محلول", "سوائل", "رنجر", "نورمال سالاين", "سالاين", "فلودز", "فلود"),
    "albumin": ("ألبومين", "البومين", "زلال"),
    "fluid bolus": ("بولص", "بولس", "جرعة سوائل"),
    # infection
    "antimicrobial": ("مضادات حيوية", "مضاد حيوي", "أنتيبيوتك", "انتيبيوتك", "أنتي", "مضاد"),
    "culture": ("زراعة", "مزرعة", "زرع", "كلتشر"),
    "source control": ("مصدر العدوى", "التحكم بالمصدر", "تفريغ الخراج"),
    # markers
    "lactate": ("لاكتات", "لاكتيت", "حمض اللاكتيك", "حمض اللبن"),
    "procalcitonin": ("بروكالسيتونين", "بي سي تي"),
    # steroids
    "corticosteroid": ("كورتيزون", "كورتيكوستيرويد", "ستيرويد", "ستيرويدات"),
    "hydrocortisone": ("هيدروكورتيزون", "هيدرو"),
    # respiratory
    "mechanical ventilation": ("تنفس صناعي", "تهوية ميكانيكية", "فنتيليتر", "جهاز التنفس", "الجهاز"),
    "intubation": ("تنبيب", "أنبوب", "أنبوبة", "إنتيوبيشن"),
    "oxygen": ("أكسجين", "اوكسجين", "أوكسجين"),
    "prone positioning": ("وضعية البطن", "برون"),
    # renal / blood
    "renal replacement therapy": ("غسيل كلى", "غسيل", "ديلزة", "دياليسس"),
    "transfusion": ("نقل دم", "نقل الدم"),
    "hemoglobin": ("هيموجلوبين", "هيموغلوبين", "خضاب"),
    # supportive
    "nutrition": ("تغذية", "أكل", "فيدنج"),
    "prophylaxis": ("وقاية", "بروفيلاكسس", "هيبارين", "كلكسان"),
    "bicarbonate": ("بيكربونات", "بيكارب"),
    # screening / scores
    "qSOFA": ("كيو صوفا", "كيوصوفا", "كيو سوفا"),
    "SOFA": ("صوفا", "سوفا"),
    "screening": ("كشف مبكر", "اكتشاف مبكر", "سكرينينج", "فحص"),
    # question words / verbs (intent, not content)
    "dose": ("جرعة", "جرعه", "دوز", "دوس", "كمية"),
    "initiate": ("أبدأ", "ابدأ", "بلش", "بلّش", "أبدي", "نبدي", "نبلش", "نبدأ"),
    "administer": ("أعطي", "اعطي", "نعطي", "أعطيه", "عطي"),
    "stop": ("أوقف", "اوقف", "نوقف", "أبطل", "نبطل"),
    "how much": ("كم", "قديش", "قد إيش", "شقد", "شكثر", "كام"),
    "appropriate": ("مناسب", "مناسبة", "صحيح", "صح", "تمام", "زين"),
    "when": ("متى", "إيمتى", "امتى", "وقت إيش"),
}

_GLOSSARY_TEXT = "\n".join(f"{en} ← {', '.join(variants)}" for en, variants in GLOSSARY.items())

# Longest variants first so "سكر الدم" wins over "دم" and "نورأدرينالين" over "نور".
_FALLBACK_PAIRS = sorted(
    ((v, en) for en, variants in GLOSSARY.items() for v in variants),
    key=lambda p: -len(p[0]),
)


def glossary_fallback(cleaned: str) -> tuple[str, list[str]]:
    """No-model substitution. Crude, but gives the keyword path real terms."""
    out, terms = cleaned, []
    for variant, canonical in _FALLBACK_PAIRS:
        if variant in out:
            out = out.replace(variant, f" {canonical} ")
            if canonical not in terms:
                terms.append(canonical)
    return re.sub(r"\s+", " ", out).strip(), terms


# ---------------------------------------------------------------------------
# Model prompt
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = f"""You normalize ICU physician questions about sepsis into English retrieval queries for the Surviving Sepsis Campaign 2026 guideline.

The question may be in English, Modern Standard Arabic, Gulf or Levantine dialect, Arabic written in Latin letters, or a mix. ICU abbreviations are common (NE, NA, HC, MAP, RRT, BP, ABx, PCT).

Rules:
1. Preserve the intent exactly. A verification question ("is this dose appropriate?") must stay a verification question. Do not turn it into a definition question, and do not answer it.
2. Copy every number, unit, comparison word (above / below / at least) and drug name exactly. If the question gives a number without a unit, keep it without a unit. Never add clinical content that is not in the question.
3. Use standard guideline terminology. Expand abbreviations. Use the glossary for dialect words.
4. If a word is unclear, use your best reading in english_query AND list the original word in "ambiguities". Never guess silently.
5. Drop greetings, fillers and politeness that carry no clinical meaning ("please help me", "thank you", "أقول", "ياريت تفيدني", "شكراً"). The rewrite is a search query, not a message.
6. "clinical_terms": 2–6 English keywords a guideline index would use for this question (drug, parameter, intervention, patient group). Add a common synonym when one exists (e.g. "antibiotics" and "antimicrobial").

Return ONLY a JSON object, no markdown fences, no commentary:
{{"language": "ar" | "en" | "mixed", "english_query": "...", "clinical_terms": ["..."], "ambiguities": ["..."]}}

Examples:
Q: على أي جلوكوز بدي بلش أعطي أنا إنسولين؟
A: {{"language": "ar", "english_query": "At what glucose level should insulin be initiated?", "clinical_terms": ["glucose", "insulin", "glycemic control", "threshold"], "ambiguities": []}}
Q: نور على 0.5 والماب 60، نضيف فازو؟
A: {{"language": "ar", "english_query": "Norepinephrine at 0.5 and MAP 60 — should vasopressin be added?", "clinical_terms": ["norepinephrine", "vasopressin", "mean arterial pressure", "vasopressor"], "ambiguities": ["0.5 (no unit given)"]}}
Q: is 30 ml/kg still the initial bolus
A: {{"language": "en", "english_query": "Is 30 mL/kg still the recommended initial crystalloid bolus?", "clinical_terms": ["crystalloid", "fluid resuscitation", "fluid bolus", "30 mL/kg"], "ambiguities": []}}

Glossary (English ← Arabic / dialect / transliterated):
{_GLOSSARY_TEXT}"""


# ---------------------------------------------------------------------------
# Result object
# ---------------------------------------------------------------------------
@dataclass
class NormalizedQuery:
    original: str                      # exactly what the physician typed / said
    cleaned: str                       # after preclean()
    script: str                        # "ar" | "en" | "mixed" from characters
    language: str                      # model's judgement (falls back to script)
    english_query: str                 # what retrieval actually searches
    clinical_terms: list[str] = field(default_factory=list)   # feed the keyword path
    ambiguities: list[str] = field(default_factory=list)      # show these to the physician
    used_fallback: bool = False        # True -> model unavailable, warn in UI

    def to_dict(self) -> dict:
        return asdict(self)


def _strip_fences(raw: str) -> str:
    raw = raw.strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)
    # tolerate a stray sentence before/after the object
    start, end = raw.find("{"), raw.rfind("}")
    return raw[start:end + 1] if start != -1 and end != -1 else raw


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------
def normalize_query(
    text: str,
    client: anthropic.Anthropic | None = None,
    model: str = NORMALIZER_MODEL,
) -> NormalizedQuery:
    """
    Turn any physician query into an English retrieval query.

    Pass the same anthropic.Anthropic client rag_pipeline.py already builds
    (it reads the key from Streamlit secrets); otherwise one is created from
    ANTHROPIC_API_KEY.
    """
    cleaned = preclean(text)
    script = detect_script(cleaned)
    if not cleaned:
        return NormalizedQuery(text, cleaned, script, script, "")

    client = client or anthropic.Anthropic()
    try:
        resp = client.messages.create(
            model=model,
            max_tokens=400,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": cleaned}],
        )
        raw = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
        data = json.loads(_strip_fences(raw))
        english = str(data.get("english_query", "")).strip()
        if not english:
            raise ValueError("empty english_query")

        ambiguities = [str(a) for a in (data.get("ambiguities") or []) if str(a).strip()]
        # Numeric guard: every number in the question must survive the rewrite.
        for n in sorted(_numbers(cleaned) - _numbers(english)):
            ambiguities.append(f"number {n} from the question is missing in the rewrite")

        return NormalizedQuery(
            original=text,
            cleaned=cleaned,
            script=script,
            language=str(data.get("language", script)),
            english_query=english,
            clinical_terms=[str(t).strip() for t in (data.get("clinical_terms") or []) if str(t).strip()][:8],
            ambiguities=ambiguities,
        )
    except Exception as exc:  # network, auth, JSON, empty output
        fallback_query, terms = glossary_fallback(cleaned)
        return NormalizedQuery(
            original=text,
            cleaned=cleaned,
            script=script,
            language=script,
            english_query=fallback_query,
            clinical_terms=terms,
            ambiguities=[f"normalizer unavailable ({type(exc).__name__}: {str(exc)[:300]}); glossary fallback used"],
            used_fallback=True,
        )


# ---------------------------------------------------------------------------
# Smoke test:  python -m src.query_normalizer      (needs ANTHROPIC_API_KEY)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    samples = [
        "على أي جلوكوز بدي بلّش أعطي أنا إنسولين؟",          # the screenshot query (Levantine)
        "شكثر السكر لازم يكون عشان نبدي إنسولين؟",           # same question, Kuwaiti
        "At what glucose level should I start insulin?",       # same question, English
        "نور على ٠.٥ والماب ٦٠، نضيف فازو؟",                  # Eastern digits + slang
        "hal 30 ml/kg lissa el bolus el awal?",                # Latin-script Arabic + English
        "is HC indicated if NE > 0.25?",                       # abbreviations
    ]
    for s in samples:
        nq = normalize_query(s)
        print("─" * 70)
        print("original :", nq.original)
        print("english  :", nq.english_query)
        print("terms    :", nq.clinical_terms)
        if nq.ambiguities:
            print("flags    :", nq.ambiguities)
        if nq.used_fallback:
            print("!! fallback used")
