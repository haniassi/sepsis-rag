"""
Voice note transcription
========================

Turns a recorded voice note into text, which then goes through the existing
RAG pipeline unchanged.

WHY A SEPARATE SERVICE
----------------------
Claude accepts text and images, not audio. Speech-to-text has to happen
before the question reaches the pipeline. This module is the only place that
touches audio; everything downstream sees a normal question string.

WHY WHISPER
-----------
Two properties matter for this use case specifically:

  1. It handles code-switching. A physician in Kuwait will say
     "شنو الـ target MAP؟" — Arabic sentence, English clinical term.
     Most speech engines mangle one or the other. Whisper generally keeps both.

  2. It knows clinical vocabulary. "norepinephrine", "qSOFA", "crystalloid"
     transcribe correctly far more often than with general-purpose engines.

WHAT THIS MODULE DELIBERATELY DOES NOT DO
-----------------------------------------
It does not translate. If the physician speaks Arabic, the transcript is
Arabic. src/query_normalizer.py then rewrites it to guideline English for
retrieval and the app shows BOTH lines — transcript and English reading —
before the question is asked. Translating here instead would hide a
failure: a mistranslated question retrieves the wrong protocol and nobody
sees why. Two visible lines let the physician catch either error.

WINDOWS NOTE
------------
Audio arrives as bytes from the browser, never touching disk except in a
temporary file that is removed immediately. No encoding issues arise.
"""

import os
import re
import tempfile
from dataclasses import dataclass


# Whisper's limit. Longer notes must be rejected clearly rather than
# truncated silently — a half-transcribed clinical question is worse than
# an error message.
MAX_AUDIO_BYTES = 25 * 1024 * 1024   # 25 MB
MIN_AUDIO_BYTES = 1000               # below this it is almost certainly empty


# VOCABULARY BIAS.
# The transcription endpoint accepts a `prompt` that primes the decoder with
# expected vocabulary. In a loud ICU this is the single largest accuracy gain
# available for drug names, scores and units without changing the model.
# Kept short — the endpoint only uses the tail of a long prompt. Drug names
# stay in Latin script even in the Arabic prompt so they come back as
# "norepinephrine", not as a transliteration the retriever cannot match.
WHISPER_PROMPT = {
    "en": (
        "ICU sepsis question. Surviving Sepsis Campaign, septic shock, MAP, "
        "SOFA, qSOFA, lactate, procalcitonin, norepinephrine, vasopressin, "
        "epinephrine, dobutamine, hydrocortisone, crystalloid, balanced "
        "crystalloids, albumin, 30 mL/kg, 65 mmHg, mmol/L, mcg/kg/min, glucose, "
        "insulin, antimicrobials, source control, renal replacement therapy, "
        "mechanical ventilation, prone positioning."
    ),
    "ar": (
        "سؤال من طبيب عناية مركزة عن الإنتان والصدمة الإنتانية. "
        "MAP, SOFA, qSOFA, لاكتات، norepinephrine نورأدرينالين، vasopressin فازوبريسين، "
        "أدرينالين، hydrocortisone هيدروكورتيزون، محاليل، ألبومين، جلوكوز، "
        "insulin إنسولين، مضادات حيوية، تنفس صناعي، غسيل كلى، "
        "mL/kg, mmHg, mmol/L, mcg/kg/min."
    ),
}


def _whisper_prompt(language_hint: str | None) -> str:
    if language_hint == "ar":
        return WHISPER_PROMPT["ar"]
    if language_hint == "en":
        return WHISPER_PROMPT["en"]
    return WHISPER_PROMPT["ar"] + " " + WHISPER_PROMPT["en"]   # auto-detect


@dataclass
class Transcription:
    text: str
    language: str | None
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.error is None and bool(self.text.strip())


def transcribe(audio_bytes: bytes, api_key: str, language_hint: str | None = None) -> Transcription:
    """
    Convert recorded audio to text.

    language_hint: "en" or "ar" if known. Leave None to auto-detect — which
    is the right default here, because a physician may switch mid-sentence
    and forcing a language can make the transcript worse, not better.
    """
    if not audio_bytes:
        return Transcription("", None, "No audio received.")

    if len(audio_bytes) < MIN_AUDIO_BYTES:
        return Transcription("", None, "Recording is too short. Please try again.")

    if len(audio_bytes) > MAX_AUDIO_BYTES:
        mb = len(audio_bytes) / (1024 * 1024)
        return Transcription(
            "", None,
            f"Recording is {mb:.1f} MB, over the 25 MB limit. Please record a shorter note."
        )

    try:
        from openai import OpenAI
    except ImportError:
        return Transcription(
            "", None,
            "The openai package is not installed. Run: pip install openai"
        )

    client = OpenAI(api_key=api_key)

    # Whisper needs a filename to infer the container format, so the bytes
    # go through a temp file. Deleted in the finally block regardless of outcome.
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name

        with open(tmp_path, "rb") as f:
            kwargs = {
                "model": "whisper-1",
                "file": f,
                "response_format": "verbose_json",
                "prompt": _whisper_prompt(language_hint),
            }
            if language_hint:
                kwargs["language"] = language_hint
            result = client.audio.transcriptions.create(**kwargs)

        text = (getattr(result, "text", "") or "").strip()
        lang = getattr(result, "language", None)

        if not text:
            return Transcription(
                "", lang,
                "Nothing was transcribed. The recording may be silent or too quiet."
            )

        return Transcription(text, lang)

    except Exception as e:
        return Transcription("", None, f"Transcription failed: {e}")

    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.unlink(tmp_path)
            except OSError:
                pass   # temp file cleanup failure must not mask a real error


def spoken_summary(answer_markdown: str) -> str:
    """
    Reduce a full answer to what should actually be read aloud.

    WHY THIS EXISTS.
    A full answer runs about a minute when spoken: the clinical statement,
    then recommendation strength, certainty grade, an OCR-correction note, a
    source name, a URL read character by character, a not-reviewed banner,
    and evidence-gap notes. That is written for the eye. A physician who
    pressed Listen because their hands were busy needs the clinical content
    and nothing else — they will read the sources when they have a hand free.

    WHAT IS KEPT.
    Prose up to the first "Source" heading, with markdown stripped.

    WHAT IS DROPPED, AND WHY EACH IS SAFE TO DROP.
      URLs                  — unreadable aloud, and on screen anyway
      "Source:" block       — same
      NOTE: banner          — spoken once at the start instead (see below)
      Evidence gap notes    — kept in the on-screen answer; too long to speak
      Markdown ** and #     — noise when read

    WHAT IS NEVER DROPPED.
    Numbers, units, comparison operators, drug names. Those are the answer.
    speakable() still runs on the result so >= is voiced, not swallowed.
    """
    text = answer_markdown

    # Cut everything from the first source/URL heading onward.
    # The heading forms vary because the model writes them; match loosely.
    cut_markers = [
        r"\n\s*\*{0,2}Sources?\s*:?\*{0,2}\s*\n",
        r"\n\s*\*{0,2}Source URL",
        r"\n\s*\*{0,2}URL\s*:",
        r"\n---",
        r"\n\s*\*{0,2}NOTE:",
        # The OCR-correction note is important on screen — it tells the
        # physician a value was corrected and should be confirmed. Spoken, it
        # is a sentence about symbols and extraction that adds nothing at the
        # bedside and buries the clinical content. The written answer keeps it.
        r"\n\s*\*{0,2}Important note:?\*{0,2}",
        r"\n\s*\*{0,2}OCR correction",
    ]
    for pat in cut_markers:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if m and m.start() > 40:          # never cut so early nothing remains
            text = text[: m.start()]

    # Strip any URL that survived inside the prose
    text = re.sub(r"https?://\S+", "", text)

    # Strip markdown emphasis and headings; keep the words
    text = re.sub(r"\*{1,3}([^*]+)\*{1,3}", r"\1", text)
    text = re.sub(r"^#{1,6}\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)   # [text](link) -> text

    # Bullets read as "dash" — drop the marker, keep the item
    text = re.sub(r"^\s*[-•*]\s+", "", text, flags=re.MULTILINE)

    # Collapse whitespace
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{2,}", ". ", text)
    text = re.sub(r"\n", " ", text)
    text = re.sub(r"\.\s*\.", ".", text).strip()

    if not text:
        return "The answer is on screen."

    # One short spoken caveat, in place of the written banner. Said first so
    # it is not lost if the listener stops early.
    return "Not yet clinically reviewed. " + text


def detect_language(text: str) -> str:
    """
    Return "ar" if the text is predominantly Arabic script, else "en".

    Decides which voice reads the answer and which unit expansions apply.
    Counts script characters rather than trusting any upstream hint, because
    the spoken text must match the ANSWER's language — and the answer follows
    the question, which the physician may have asked in either language
    regardless of what was selected for recording.

    Latin-letter tokens inside an Arabic answer (MAP, SSC, mmHg) are expected
    and do not flip the result: a physician's Arabic sentence about MAP is
    still an Arabic sentence.
    """
    if not text:
        return "en"
    arabic = sum(1 for ch in text if "\u0600" <= ch <= "\u06FF")
    latin = sum(1 for ch in text if ch.isascii() and ch.isalpha())
    return "ar" if arabic > latin else "en"


def speakable(text: str) -> str:
    """
    Rewrite clinical notation so a text-to-speech engine reads it correctly.

    THIS EXISTS BECAUSE OF A SPECIFIC RISK.

    A screen shows ">= 180 mg/dL" and the eye reads it correctly. A speech
    engine may say "one hundred eighty milligrams per deciliter" and drop the
    operator entirely — turning a threshold into a target. The physician
    cannot re-read a spoken number; they hear it once.

    Given that OCR already misread three of these operators in the source
    document, silently losing them again at the output stage would be the
    same failure twice.

    Only applied to spoken output. The displayed text keeps its symbols.
    """
    if not text:
        return text

    lang = detect_language(text)

    if lang == "ar":
        # Arabic voice. Units are given in Arabic so the TTS engine does not
        # attempt to pronounce Latin abbreviations with Arabic phonology,
        # which is unintelligible. The comparison operators are the same
        # risk in either language: a swallowed ≥ inverts a threshold.
        replacements = [
            ("≥", " أكبر من أو يساوي "),
            (">=", " أكبر من أو يساوي "),
            ("≤", " أقل من أو يساوي "),
            ("<=", " أقل من أو يساوي "),
            (">", " أكبر من "),
            ("<", " أقل من "),

            ("mg/dL", " ملليغرام لكل ديسيلتر "),
            ("mL/kg", " ملليلتر لكل كيلوغرام "),
            ("mmol/L", " ملليمول لكل لتر "),
            ("mmHg", " ملليمتر زئبق "),
            ("mm Hg", " ملليمتر زئبق "),
            ("cmH2O", " سنتيمتر ماء "),
            ("mcg/kg/min", " ميكروغرام لكل كيلوغرام في الدقيقة "),

            # Abbreviations stay Latin but are spaced so they are spelled
            ("SpO2", " S P O 2 "),
            ("PaO2", " P A O 2 "),
            ("FiO2", " F I O 2 "),
            ("qSOFA", " Q SOFA "),
        ]
    else:
        replacements = [
            # comparison operators — the highest-risk substitutions
            ("≥", " greater than or equal to "),
            (">=", " greater than or equal to "),
            ("≤", " less than or equal to "),
            ("<=", " less than or equal to "),
            (">", " greater than "),
            ("<", " less than "),

            # units, so they are not spelled out letter by letter
            ("mg/dL", " milligrams per deciliter "),
            ("mL/kg", " millilitres per kilogram "),
            ("mmol/L", " millimoles per litre "),
            ("mmHg", " millimetres of mercury "),
            ("mm Hg", " millimetres of mercury "),
            ("cmH2O", " centimetres of water "),
            ("mcg/kg/min", " micrograms per kilogram per minute "),

            # clinical abbreviations that are read as words, not letters
            ("SpO2", " S P O 2 "),
            ("PaO2", " P A O 2 "),
            ("FiO2", " F I O 2 "),
            ("qSOFA", " Q SOFA "),
        ]

    out = text
    for symbol, spoken in replacements:
        out = out.replace(symbol, spoken)

    # collapse the extra spaces introduced above
    return " ".join(out.split())
