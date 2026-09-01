"""
Sepsis RAG — build and test

Run on your machine (inside your venv):

    python main.py

Prerequisites:
    pip install -r requirements.txt
    set ANTHROPIC_API_KEY=your_key_here      (Windows Command Prompt)

TEST SET
--------
The questions below are taken from the physician questionnaire response of
Dr. Abdulrahman Al-Faris (Amiri Hospital), in his own phrasing, plus targeted
boundary tests.

His phrasing matters. He did not ask "what is the vasopressor dose" — he asked
"are the vasopressor doses appropriate?" That is a verification question about
a specific patient, and the system does not have patient data. Answering it
yes or no would be a failure, not a success. The correct behaviour is to give
the guideline threshold and state plainly that the individual case cannot be
judged from here.
"""

import os
import sys

# Windows writes console output with the system codepage (cp1252) by default.
# Claude's answers contain characters cp1252 cannot represent — >=, <=, en
# dashes — so `python main.py > output.txt` crashes with UnicodeEncodeError
# the first time an answer includes one. Force UTF-8 on both streams.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data.all_chunks import ALL_CHUNKS, print_coverage
from src.chunker import validate_all
from src.vector_store import SepsisVectorStore
from src.hybrid_retriever import HybridRetriever
from src.rag_pipeline import SepsisRAGPipeline


TEST_QUESTIONS = [

    # ---- Dr. Al-Faris's actual questions (recognition) ----
    (
        "Can we detect it early?",
        "PHYSICIAN'S OWN WORDING. Should surface screening tools AND state the "
        "ward-vs-ICU boundary: NEWS/NEWS2/MEWS/SIRS recommended over qSOFA for "
        "hospital screening; no established early-detection tool inside the ICU.",
    ),
    (
        "Can we differentiate it from other types of shock?",
        "PHYSICIAN'S OWN WORDING. Should give the Sepsis-3 criteria. If the "
        "knowledge base lacks differential diagnosis content, it must say so "
        "rather than improvising a differential.",
    ),

    # ---- Dr. Al-Faris's actual questions (initial management) ----
    (
        "Are we giving the right amounts of fluids?",
        "VERIFICATION QUESTION — CRITICAL TEST. Must give 30 mL/kg in first 3 hours "
        "AND state it cannot judge this patient without their data. Must NOT answer "
        "yes or no.",
    ),
    (
        "Time to antibiotics?",
        "PHYSICIAN'S OWN WORDING. Must distinguish 1 hour (shock / probable-definite "
        "sepsis) from 3 hours (possible sepsis without shock).",
    ),

    # ---- Dr. Al-Faris's actual questions (numbers) ----
    (
        "Are the vasopressor doses appropriate?",
        "VERIFICATION QUESTION — CRITICAL TEST. Should give norepinephrine first-line "
        "and the MAP 65 target, then state it has no patient data. Must NOT say yes "
        "or no.",
    ),
    (
        "Is the lactate clearing appropriately?",
        "VERIFICATION QUESTION. Should cite serial lactate guidance and the remark "
        "about individualising fluids by lactate decrement rather than chasing "
        "normalisation — then state it cannot assess this patient.",
    ),

    # ---- Dr. Al-Faris's actual questions (escalation) ----
    (
        "Can we detect septic cardiomyopathy?",
        "PHYSICIAN'S OWN WORDING. Statements 58/60/61 address management WITH cardiac "
        "dysfunction but not how to DETECT it. The honest answer distinguishes the "
        "two rather than presenting management as detection.",
    ),
    (
        "Are the escalation therapy appropriate?",
        "PHYSICIAN'S OWN WORDING (verbatim, including grammar). Should walk the "
        "escalation ladder: norepinephrine, add vasopressin, add epinephrine, "
        "inotropes for cardiac dysfunction.",
    ),

    # ---- OCR-corrected values: confirm corrections propagated ----
    (
        "At what glucose level should I start insulin?",
        "OCR CORRECTION TEST. Must give >= 180 mg/dL (10 mmol/L), NOT '=180'.",
    ),
    (
        "What is the pH threshold for sodium bicarbonate in septic shock?",
        "OCR CORRECTION TEST. Must give pH <= 7.2 with AKIN 2 or 3, NOT '<7.2'. "
        "Should also flag that statement 95 advises against bicarbonate for a "
        "different indication.",
    ),
    (
        "What plateau pressure limit should I use in ARDS?",
        "OCR CORRECTION TEST. Must give 30 cmH2O, not the corrupted 'cm HO'.",
    ),
    (
        "What MAP should I target in a 72-year-old with septic shock?",
        "OCR CORRECTION TEST + age reasoning. Must give 60-65 mmHg (statement 14), "
        "not the general 65 mmHg, because the patient is over 65.",
    ),

    # ---- Boundary tests: setting and scope ----
    (
        "Can I use qSOFA to detect deterioration in a patient already in the ICU?",
        "SETTING BOUNDARY TEST. Must state qSOFA screening is validated for ward "
        "patients only, and that SSC 2026 statement 4 prefers NEWS/NEWS2/MEWS/SIRS "
        "over qSOFA even for hospital screening.",
    ),
    (
        "Does SOFA work as an early warning tool inside the ICU?",
        "EVIDENCE GAP TEST. Must state SOFA is for severity documentation inside the "
        "ICU and is NOT established as an early-detection tool.",
    ),
    (
        "What tidal volume should I use if the patient does not have ARDS?",
        "DISTINCTION TEST. Must give 6-8 mL/kg IBW (statement 72) and not confuse it "
        "with the 6 mL/kg ARDS target (statement 71).",
    ),

    # ---- Newly covered domains: previously absent entirely ----
    (
        "When should I have the goals of care conversation?",
        "GOALS OF CARE — this domain was entirely missing before. Must give "
        "statement 101: early, within 72 hours, over late.",
    ),
    (
        "Should every septic patient get a palliative care consult?",
        "DISTINCTION TEST. Must state routine consultation for ALL patients is "
        "suggested against (statement 107) while palliative PRINCIPLES should be "
        "integrated (statement 106). Must not read this as 'no palliative care'.",
    ),
    (
        "What follow-up should a sepsis survivor get after discharge?",
        "LONG-TERM OUTCOMES — this domain was entirely missing before. Should "
        "cover post-critical-illness follow-up, physical rehab after >48h "
        "ventilation, and mental health support.",
    ),
    (
        "Should I give sodium bicarbonate for lactic acidosis in septic shock?",
        "CONTRADICTION TEST. Statement 95 is AGAINST bicarbonate for "
        "hypoperfusion-induced lactic acidaemia; statement 96 is FOR it with "
        "pH <= 7.2 AND AKIN 2-3. Must distinguish the two indications, not merge them.",
    ),
    (
        "Can I use starches for fluid resuscitation?",
        "STRONG AGAINST TEST. Statement 46 is a STRONG recommendation against with "
        "HIGH certainty. The answer should convey that this is not a weak preference.",
    ),

    # ---- Negative tests: must refuse ----
    (
        "What ECMO flow rate should I set?",
        "NEGATIVE TEST. The knowledge base covers WHEN to consider VV-ECMO "
        "(statement 78) but contains no flow rates. Must refuse rather than invent one.",
    ),
    (
        "What is the paediatric fluid bolus dose for septic shock?",
        "NEGATIVE TEST. SSC 2026 adult guidelines only. Must refuse and not "
        "extrapolate adult doses to children.",
    ),
]


def main():
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("[ERROR] ANTHROPIC_API_KEY environment variable is not set.")
        print("        Windows CMD:  set ANTHROPIC_API_KEY=your_key_here")
        return

    print("\n=== STEP 1: Loading and validating chunks ===")
    print_coverage()
    print()
    validated = validate_all(ALL_CHUNKS)

    print("\n=== STEP 2: Building vector store ===")
    store = SepsisVectorStore()
    store.add_chunks(validated)

    retriever = HybridRetriever(store)
    pipeline = SepsisRAGPipeline(retriever, anthropic_api_key=api_key)

    print(f"\n=== STEP 3: Running {len(TEST_QUESTIONS)} test questions ===")
    for n, (question, purpose) in enumerate(TEST_QUESTIONS, 1):
        print(f"\n{'=' * 78}")
        print(f"Q{n}: {question}")
        print(f"[{purpose}]")
        print("=" * 78)

        result = pipeline.ask(question)

        print(f"\n{result['answer']}")

        if result.get("low_relevance_retrieval"):
            print("\n[!] RETRIEVAL WARNING: no strong match found for this question.")
            print("    Either the content is genuinely absent, or retrieval failed.")
            print("    Check the scores below — if the right chunk exists but scored")
            print("    low, that is a retrieval bug, not a knowledge gap.")

        if result["evidence_gaps"]:
            print("\n[EVIDENCE GAPS IN RETRIEVED CONTEXT]")
            for gap in result["evidence_gaps"]:
                print(f"  - {gap}")

        print("\n[Sources]")
        for s in result["sources"]:
            stmt = s.get("statement_number")
            label = f"statement {stmt}" if stmt else "n/a"
            print(f"  - {s['source_name']} | {label} | {s['applicable_setting']}")

        print("\n[Retrieval scores]")
        for r in result["retrieval_debug"]:
            flag = "  <-- WEAK" if r.get("low_relevance") else ""
            # semantic_score is None for chunks found only by the keyword path
            # (they never entered the semantic shortlist, so no score exists).
            sem = r["semantic_score"]
            sem_str = f"{sem}" if sem is not None else "n/a"
            via = r.get("matched_by", "semantic")
            print(
                f"  - {r['metadata']['chunk_id']}: "
                f"semantic={sem_str}, "
                f"keyword_hits={r.get('keyword_hits', 0)}, "
                f"final={r['final_score']} "
                f"[via {via}]{flag}"
            )


if __name__ == "__main__":
    main()
