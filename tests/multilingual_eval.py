# -*- coding: utf-8 -*-
"""
tests/multilingual_eval.py
==========================
Does retrieval find the right SSC 2026 chunk when the same question is asked
in English, Modern Standard Arabic, Kuwaiti/Gulf dialect, and Arabic mixed
with English terms?

    python -m tests.multilingual_eval          # AFTER:  through query_normalizer
    python -m tests.multilingual_eval --raw    # BEFORE: raw text straight into retrieve()

Run both and keep the two tables — that is the before/after evidence.

A "hit" = at least one of the top-3 chunks contains every term of one of the
expected term-sets (checked against chunk text + keywords, lower-cased). This
avoids depending on statement numbering.

Needs ANTHROPIC_API_KEY for the non-raw mode. Windows: stdout is set to UTF-8.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from data.all_chunks import ALL_CHUNKS                  # noqa: E402
from src.vector_store import SepsisVectorStore          # noqa: E402
from src.hybrid_retriever import HybridRetriever        # noqa: E402

RAW = "--raw" in sys.argv
if not RAW:
    from src.query_normalizer import normalize_query    # noqa: E402

TOP_K = 3

# Each case: the SAME question in several forms. "expect" is a list of
# alternative term-sets; any set fully present in a top-3 chunk counts as a hit.
CASES = [
    {
        "name": "Insulin start threshold",
        "expect": [{"glucose", "insulin"}],
        "forms": {
            "en":    "At what glucose level should insulin be started?",
            "msa":   "عند أي مستوى من الجلوكوز يُبدأ الإنسولين؟",
            "gulf":  "شكثر السكر لازم يكون عشان نبدي إنسولين؟",
            "lev":   "على أي جلوكوز بدي بلّش أعطي أنا إنسولين؟",     # the screenshot
            "mixed": "على أي glucose نبدي insulin؟",
        },
    },
    {
        "name": "MAP target",
        "expect": [{"map", "65"}, {"mean arterial pressure", "65"}],
        "forms": {
            "en":    "What MAP target should we aim for in septic shock?",
            "msa":   "ما هدف الضغط الشرياني المتوسط في الصدمة الإنتانية؟",
            "gulf":  "الماب لازم يكون شكثر بالشوك الإنتاني؟",
            "mixed": "شنو الـ MAP target في الصدمة الإنتانية؟",
        },
    },
    {
        "name": "Initial crystalloid volume",
        "expect": [{"30 ml/kg"}],
        "forms": {
            "en":    "How much crystalloid should be given initially?",
            "msa":   "ما كمية المحاليل البلورية الأولية الموصى بها؟",
            "gulf":  "كم محاليل نعطي أول شي؟",
            "mixed": "بولص الـ crystalloid الأول كم mL/kg؟",
        },
    },
    {
        "name": "First-line vasopressor",
        "expect": [{"norepinephrine", "first"}],
        "forms": {
            "en":    "Which vasopressor is first-line?",
            "msa":   "ما رافع الضغط الأول في الصدمة الإنتانية؟",
            "gulf":  "أي بريسور نبدي فيه أول؟",
            "mixed": "أول vasopressor نبدأ فيه شنو؟",
        },
    },
    {
        "name": "Adding vasopressin",
        "expect": [{"vasopressin"}],
        "forms": {
            "en":    "When should vasopressin be added to norepinephrine?",
            "msa":   "متى يُضاف الفازوبريسين إلى النورأدرينالين؟",
            "gulf":  "متى نضيف فازو على النور؟",
            "mixed": "النور على 0.5، نضيف vasopressin؟",
        },
    },
    {
        "name": "Hydrocortisone in shock",
        "expect": [{"hydrocortisone"}, {"corticosteroid"}],
        "forms": {
            "en":    "When is hydrocortisone indicated in septic shock?",
            "msa":   "متى يُستطب الهيدروكورتيزون في الصدمة الإنتانية؟",
            "gulf":  "متى نعطي كورتيزون بالشوك؟",
            "mixed": "الـ hydrocortisone متى نبديه؟",
        },
    },
    {
        "name": "Lactate-guided resuscitation",
        "expect": [{"lactate"}],
        "forms": {
            "en":    "Should resuscitation be guided by lactate?",
            "msa":   "هل يُوجَّه الإنعاش بقياس اللاكتات؟",
            "gulf":  "نمشي على اللاكتات بالإنعاش؟",
            "mixed": "نستخدم الـ lactate نوجه فيه الـ resuscitation؟",
        },
    },
    {
        "name": "qSOFA as sole screen",
        "expect": [{"qsofa"}],
        "forms": {
            "en":    "Can qSOFA be used alone to screen for sepsis?",
            "msa":   "هل يمكن استخدام qSOFA وحده لكشف الإنتان؟",
            "gulf":  "ينفع نعتمد على كيو صوفا بس للكشف؟",
            "mixed": "الـ qSOFA لحاله يكفي للـ screening؟",
        },
    },
    {
        "name": "Antimicrobial timing",
        "expect": [{"antimicrobial", "hour"}, {"antibiotic", "hour"}],
        "forms": {
            "en":    "How quickly should antimicrobials be started in septic shock?",
            "msa":   "خلال كم ساعة تُعطى المضادات الحيوية في الصدمة الإنتانية؟",
            "gulf":  "المضاد لازم ينعطى خلال كم ساعة بالشوك؟",
            "mixed": "الـ antibiotics خلال كم ساعة في الصدمة الإنتانية؟",
        },
    },
    {
        "name": "Balanced crystalloids vs saline",
        "expect": [{"balanced"}, {"saline"}],
        "forms": {
            "en":    "Balanced crystalloids or normal saline?",
            "msa":   "المحاليل المتوازنة أم المحلول الملحي العادي؟",
            "gulf":  "رنجر ولا نورمال سالاين؟",
            "mixed": "balanced crystalloids ولا saline؟",
        },
    },
]


def chunk_text(r: dict) -> str:
    meta = r.get("metadata") or {}
    return f"{r.get('content', '')} {meta.get('keywords', '')}".lower()


def is_hit(results: list[dict], expect: list[set[str]]) -> bool:
    for r in results[:TOP_K]:
        text = chunk_text(r)
        if any(all(term in text for term in alt) for alt in expect):
            return True
    return False


def main() -> None:
    # Built exactly as app.py builds it.
    store = SepsisVectorStore()
    store.add_chunks(ALL_CHUNKS)
    retriever = HybridRetriever(store)

    mode = "BEFORE (raw text)" if RAW else "AFTER (query_normalizer)"
    print(f"\n{'=' * 72}\n{mode}\n{'=' * 72}")

    totals: dict[str, list[int]] = {}   # form -> [hits, n]
    for case in CASES:
        print(f"\n{case['name']}")
        for form, text in case["forms"].items():
            if RAW:
                query, terms = text, []
            else:
                nq = normalize_query(text)
                query, terms = nq.english_query, nq.clinical_terms

            results = retriever.retrieve(query, n_results=TOP_K, extra_keywords=terms)
            hit = is_hit(results, case["expect"])
            top = results[0]["final_score"] if results else 0.0

            t = totals.setdefault(form, [0, 0])
            t[0] += int(hit)
            t[1] += 1

            print(f"   {'✓' if hit else '✗'} {form:<5} top={top:.2f}  {text}")
            if not RAW and query != text:
                print(f"            → {query}")
                if nq.ambiguities:
                    print(f"            ! {nq.ambiguities}")

    print(f"\n{'-' * 72}\nhit@{TOP_K} by form")
    for form, (h, n) in totals.items():
        print(f"   {form:<6} {h}/{n}   {100 * h / n:5.1f}%")
    print()


if __name__ == "__main__":
    main()
