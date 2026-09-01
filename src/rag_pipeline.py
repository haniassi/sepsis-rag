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

import anthropic

from src.hybrid_retriever import HybridRetriever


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

    def ask(self, question: str, n_results: int = 4, where: dict | None = None) -> dict:
        results = self.retriever.retrieve(question, n_results=n_results, where=where)

        if not results:
            return {
                "answer": "I don't have a documented protocol for this in the current knowledge base.",
                "sources": [],
                "unreviewed_warning": False,
                "evidence_gaps": [],
                "low_relevance_retrieval": True,
                "retrieval_debug": [],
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
Physician's question: {question}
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
        }
