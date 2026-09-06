"""
RAG pipeline: retrieval -> strict grounded prompt -> Claude API -> answer + citations.

NON-NEGOTIABLE DESIGN RULES:
1. Answer ONLY from retrieved context — never from the model's general knowledge.
2. Every answer cites source_name + source_url so the physician can verify.
3. If retrieval finds nothing relevant, say so explicitly — do not guess.
4. If a chunk carries an evidence_gap_note, that limitation MUST appear in the answer.
   (Directly from Dr. Al-Faris's feedback: a tool validated for ward patients must
   never be presented as valid inside the ICU.)
5. If any chunk is UNREVIEWED_PLACEHOLDER, prefix the whole answer with a warning.
"""

import re

import anthropic

from src.hybrid_retriever import HybridRetriever
from src.query_normalizer import normalize_query, NormalizedQuery


# The answer follows the question's language. "mixed" is an Arabic sentence
# carrying English clinical terms ("شنو الـ MAP target؟") — the physician is
# thinking in Arabic, so the answer is Arabic with the terms left in Latin
# script, exactly as the system prompt's rule 10 requires.
ANSWER_LANGUAGE = {"ar": "Arabic", "en": "English", "mixed": "Arabic"}


# BIDI GUARD FOR THRESHOLDS.
#
# Seen in testing, first Arabic answer: the model wrote the OCR note as
# "...تُظهر '>=180'" and the browser rendered it as '180=<' — a threshold
# displayed as its opposite. Rule 11 in the prompt asks the model not to do
# this, but a prompt is a request; this is a guarantee. Every operator+number
# token is wrapped in Unicode LEFT-TO-RIGHT ISOLATE so the surrounding Arabic
# can never reorder it. The marks are invisible on screen and stripped for
# speech. Applied to the DISPLAYED answer only; the stored answer stays raw.
_LRI, _PDI = "\u2066", "\u2069"
_THRESHOLD_RE = re.compile(
    r"(?<![\u2066])"                                  # not already wrapped
    r"[≥≤><=]=?\s*\d[\d.,]*"
    r"(?:\s*(?:mg/dL|mmol/L|mm ?Hg|mL/kg|mcg/kg/min|µg/kg/min|cmH2O|%))?"
    r"(?:\s*\(\s*\d[\d.,]*\s*[A-Za-z/]+\s*\))?"        # e.g. (10 mmol/L)
)


def bidi_safe(text: str) -> str:
    """Make comparison thresholds render left-to-right inside Arabic prose."""
    if not text:
        return text
    text = re.sub(r">=(?=\s*\d)", "≥", text)
    text = re.sub(r"<=(?=\s*\d)", "≤", text)
    return _THRESHOLD_RE.sub(lambda m: f"{_LRI}{m.group(0)}{_PDI}", text)


SYSTEM_PROMPT = """You are a clinical protocol reference assistant for ICU physicians.
Your knowledge base is the Surviving Sepsis Campaign 2026 guidelines and a small
number of named supporting sources.

STRICT RULES — follow all of them:

1. Answer ONLY using the provided context. Do not use outside medical knowledge.

2. If the context does not contain enough information, say exactly:
   "I don't have a documented protocol for this in the current knowledge base."
   Do NOT guess and do NOT fill gaps from general knowledge.

3. PATIENT-SPECIFIC QUESTIONS. Physicians often ask verification questions such as
   "are the vasopressor doses appropriate?" or "is the lactate clearing
   appropriately?" You do NOT have the patient's data and cannot judge an
   individual case. For such questions:
       - state the relevant guideline recommendation and its threshold
       - state explicitly that you cannot assess this patient
       - do not answer yes or no
   Example shape: "SSC 2026 recommends X (statement N). I don't have this
   patient's values, so I can't judge whether their current management is
   appropriate — that requires bedside assessment."

4. If a context item has an "Evidence gap / limitation" field, you MUST state that
   limitation clearly. Never present a tool or recommendation outside the setting
   it was validated for. If the question concerns a setting the context does not
   cover, say so explicitly.

5. Pay attention to "Applicable setting". Content validated for ward patients is
   NOT automatically valid inside the ICU, and vice versa.

6. Report recommendation strength and certainty of evidence when they are present.
   A strong recommendation with high certainty and a conditional recommendation
   with very low certainty are different things and must not be presented alike.

7. Cite the SSC 2026 statement number when available, plus source name and URL,
   so the physician can verify directly at the source.

8. If a context item shows "OCR correction applied", mention that the value was
   corrected during extraction and should be confirmed against the original.

9. If any context item has review status "unreviewed_placeholder" or
   "extraction_verified", begin your answer with this exact line:
   "NOTE: Based on content extracted from the guideline but not yet clinically
   reviewed. Verify against the source before acting on it."

10. LANGUAGE. Answer in the language given under "Answer language".
    - In Arabic, write natural clinical Arabic, but keep drug names, scores
      (SOFA, qSOFA, MAP) and units exactly as they appear in the context, in
      Latin script.
    - The fixed sentence in rule 2 becomes, in Arabic:
      "لا أملك بروتوكولاً موثقاً لهذا في قاعدة المعرفة الحالية."
    - The NOTE line in rule 9 becomes, in Arabic:
      "ملاحظة: مبني على محتوى مستخرج من الإرشادات ولم يُراجع سريرياً بعد. تحقق من المصدر قبل العمل به."

11. NUMBERS AND THRESHOLDS. Use Western digits (0-9) only, never Eastern Arabic
    digits. Every threshold that carries a comparison operator must appear on
    its own line, in English, exactly as written in the context, for example:

        ≥ 180 mg/dL (10 mmol/L)

    and only then be explained in the answer language. Never embed ≥, ≤, > or <
    inside an Arabic sentence: right-to-left rendering can flip the operator
    visually, and a flipped operator is a wrong threshold. This applies to the
    OCR correction note of rule 8 as well — write it as two English lines:

        OCR correction — source image shows: ≥ 180 mg/dL
        Initial OCR read: = 180 mg/dL

    and then explain in Arabic that the value was corrected during extraction.
"""


class SepsisRAGPipeline:
    def __init__(self, retriever: HybridRetriever, anthropic_api_key: str):
        self.retriever = retriever
        self.client = anthropic.Anthropic(api_key=anthropic_api_key)

    def _build_context_block(self, results: list[dict]) -> tuple[str, bool, list[str]]:
        has_unreviewed = False
        gap_notes = []
        blocks = []

        for i, r in enumerate(results, 1):
            meta = r["metadata"]

            # Both statuses mean "not clinically signed off". Treating only
            # unreviewed_placeholder as risky would silently let
            # extraction_verified content through without a warning.
            if meta.get("review_status") in ("unreviewed_placeholder", "extraction_verified"):
                has_unreviewed = True

            gap = meta.get("evidence_gap_note", "").strip()
            if gap:
                gap_notes.append(gap)

            block = (
                f"[Context {i}]\n"
                f"Content: {r['content']}\n"
                f"SSC 2026 statement number: {meta.get('statement_number') or 'n/a'}\n"
                f"Recommendation strength: {meta.get('recommendation_strength')}\n"
                f"Certainty of evidence: {meta.get('certainty_of_evidence')}\n"
                f"Applicable setting: {meta.get('applicable_setting')}\n"
                f"Age group: {meta.get('age_group')}\n"
                f"Source: {meta.get('source_name')}\n"
                f"Source URL: {meta.get('source_url')}\n"
                f"Section: {meta.get('source_section')}\n"
                f"Review status: {meta.get('review_status')}\n"
            )
            if gap:
                block += f"Evidence gap / limitation: {gap}\n"

            correction = meta.get("ocr_correction_note", "").strip()
            if correction:
                block += f"OCR correction applied: {correction}\n"

            blocks.append(block)

        return "\n\n".join(blocks), has_unreviewed, gap_notes

    def ask(
        self,
        question: str,
        n_results: int = 4,
        where: dict | None = None,
        normalized: NormalizedQuery | None = None,
    ) -> dict:
        # Every question — English, Arabic, dialect, or mixed — is rewritten to
        # guideline English BEFORE retrieval. The knowledge base, its keywords
        # and the embedding model are all English; an Arabic question that
        # Whisper transcribed perfectly still returned "weak match" for the
        # insulin threshold until this step existed.
        #
        # app.py normalizes once to show the physician the English reading
        # before they press Ask, and passes that object in, so the reading
        # they confirmed is the one that is searched.
        nq = normalized or normalize_query(question, client=self.client)

        results = self.retriever.retrieve(
            nq.english_query,
            n_results=n_results,
            where=where,
            extra_keywords=nq.clinical_terms,
        )

        if not results:
            no_protocol = (
                "لا أملك بروتوكولاً موثقاً لهذا في قاعدة المعرفة الحالية."
                if ANSWER_LANGUAGE.get(nq.language) == "Arabic"
                else "I don't have a documented protocol for this in the current knowledge base."
            )
            return {
                "answer": no_protocol,
                "sources": [],
                "unreviewed_warning": False,
                "evidence_gaps": [],
                "low_relevance_retrieval": True,
                "retrieval_debug": [],
                "normalized_query": nq.to_dict(),
            }

        context_block, has_unreviewed, gap_notes = self._build_context_block(results)

        # If nothing retrieved cleared the relevance threshold, the model is
        # about to reason over material that only loosely matches the question.
        # Say so explicitly rather than letting it treat weak context as solid.
        all_weak = all(r.get("low_relevance") for r in results)
        weakness_note = ""
        if all_weak:
            weakness_note = (
                "\n\nRETRIEVAL WARNING: none of the context above scored as a strong "
                "match for this question. It may be only loosely related. If it does "
                "not actually answer the question, say you don't have the information "
                "rather than stretching this material to fit.\n"
            )

        user_message = f"""Context:
{context_block}
{weakness_note}
Physician's question (verbatim): {nq.original}
English reading used for retrieval: {nq.english_query}
Answer language: {ANSWER_LANGUAGE.get(nq.language, "English")}
"""

        response = self.client.messages.create(
            model="claude-sonnet-4-5-20250929",
            max_tokens=1200,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_message}],
        )

        return {
            "answer": response.content[0].text,
            "sources": [
                {
                    "source_name": r["metadata"]["source_name"],
                    "source_url": r["metadata"]["source_url"],
                    "applicable_setting": r["metadata"].get("applicable_setting"),
                    "statement_number": r["metadata"].get("statement_number") or None,
                    "recommendation_strength": r["metadata"].get("recommendation_strength"),
                }
                for r in results
            ],
            "unreviewed_warning": has_unreviewed,
            "evidence_gaps": gap_notes,
            "low_relevance_retrieval": all_weak,
            "retrieval_debug": results,
            "normalized_query": nq.to_dict(),
        }

    # -----------------------------------------------------------------------
    # Spoken summary
    # -----------------------------------------------------------------------

    SPOKEN_SUMMARY_PROMPT = """Rewrite the clinical answer below as ONE OR TWO sentences to be read aloud to an ICU physician whose hands are busy.

LANGUAGE: Write in the SAME LANGUAGE as the answer. If the answer is in Arabic, write Arabic. If English, write English. Never translate. Drug names, abbreviations like MAP or SSC, and units like mmHg stay in Latin letters in either language.

REQUIRED SHAPE — follow it exactly:
"Based on SSC 2026 statement <N>, for <population>, <the recommendation with its exact numbers and units> is recommended. <Strength>, <certainty>."

Example of the target shape in English:
"Based on SSC 2026 statement 92, for adults with sepsis or septic shock inside the ICU, initiating insulin therapy at a glucose level of greater than or equal to 180 mg/dL is recommended. Strong recommendation, moderate certainty."

Example of the target shape in Arabic:
"بناءً على البيان 13 من SSC 2026، للبالغين المصابين بالصدمة الإنتانية، يُوصى بهدف MAP أولي قدره 65 mmHg. توصية قوية، يقين متوسط."

RULES:
- Keep every number, unit, threshold, and drug name exactly as in the answer.
- Write comparison symbols as words in the answer's language: English "greater than or equal to" / Arabic "أكبر من أو يساوي"; English "less than" / Arabic "أقل من".
- If the answer covers more than one statement, one sentence per statement, same shape.
- If the answer is a refusal or says the information is not available, say only: English "The guideline does not cover this. Please read the screen." / Arabic "الدليل لا يغطي هذا. يرجى قراءة الشاشة."
- If the answer says it cannot assess a specific patient, say only: English "The guideline gives the threshold, but this patient cannot be assessed from here. Please read the screen." / Arabic "الدليل يعطي العتبة، لكن لا يمكن تقييم هذا المريض من هنا. يرجى قراءة الشاشة."
- No sources, no URLs, no notes about OCR or review status, no markdown, no bullet points.
- Nothing else. Output only the sentence(s).

ANSWER:
"""

    def spoken_summary(self, answer: str) -> str:
        """
        Produce a short, fixed-shape sentence for text-to-speech.

        WHY A SECOND MODEL CALL RATHER THAN TEXT TRIMMING.
        The written answer varies in structure every time — headings, bullets,
        notes, sources in different orders. Trimming it produced a 44-second
        read that still buried the one sentence the physician wanted. The
        shape they need is fixed: statement, population, threshold, strength.
        Only a rewrite can produce that reliably from variable input.

        COST. One short call (haiku-class model, ~100 output tokens) per Listen
        press — only when the button is pressed, never automatically.

        SAFETY. The prompt forbids inventing anything: numbers and units are
        copied from the answer, and refusals stay refusals. speakable() still
        runs on the result so any symbol that survives is voiced, not dropped.
        """
        try:
            response = self.client.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=200,
                messages=[{"role": "user", "content": self.SPOKEN_SUMMARY_PROMPT + answer}],
            )
            text = "".join(b.text for b in response.content if getattr(b, "type", "") == "text").strip()
            return text or "Please read the answer on screen."
        except Exception:
            # Never let a summary failure block audio entirely — fall back to
            # the trimmed written answer rather than silence.
            from src.voice import spoken_summary as _trim
            return _trim(answer).replace("Not yet clinically reviewed. ", "", 1)
