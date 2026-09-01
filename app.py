"""
Sepsis Clinical Reference — Streamlit interface
================================================

Run:
    streamlit run app.py

DESIGN CONSTRAINTS — these come from the project, not from taste
---------------------------------------------------------------

1. NOTHING HERE IS CLINICALLY REVIEWED YET.
   Every chunk is EXTRACTION_VERIFIED. The banner saying so is not
   decoration; it is the reason a physician can look at this at all. It is
   not dismissable and does not scroll away.

2. THE SYSTEM DOES NOT HAVE PATIENT DATA.
   Dr. Al-Faris's real questions were verification questions —
   "Are the vasopressor doses appropriate?" A yes/no answer to that would be
   a failure. The interface states this up front so the physician knows what
   kind of tool this is before typing.

3. SOURCE LINKS ARE THE POINT.
   The value is not that the model answers; it is that the physician can
   reach the exact statement in seconds and check it. Statement numbers and
   links are given prominence, not tucked into a footnote.

4. EVIDENCE GAPS AND SETTING LIMITS ARE SURFACED, NOT BURIED.
   A tool validated for ward patients presented without that qualifier in an
   ICU is the specific failure Dr. Al-Faris warned about.

5. RETRIEVAL WEAKNESS IS SHOWN.
   When nothing scored as a strong match, the physician sees that. Otherwise
   "I don't have this" is indistinguishable from a retrieval bug — a
   distinction that cost real debugging time in this project.

WINDOWS NOTE
------------
Streamlit handles its own output encoding, so the stdout reconfiguration
needed by the CLI scripts is not required here. Any file read/write below
still specifies UTF-8 explicitly.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st

from data.all_chunks import ALL_CHUNKS, coverage_report
from src.chunker import validate_all
from src.vector_store import SepsisVectorStore
from src.hybrid_retriever import HybridRetriever
from src.rag_pipeline import SepsisRAGPipeline


st.set_page_config(
    page_title="Sepsis Clinical Reference",
    page_icon="🩺",
    layout="centered",           # centred, not wide — most access is by phone
    initial_sidebar_state="collapsed",
)


# ---------------------------------------------------------------------------
# Pipeline (built once, cached across reruns)
# ---------------------------------------------------------------------------

@st.cache_resource(show_spinner="Loading knowledge base…")
def build_pipeline(api_key: str):
    """
    Build the vector store and pipeline once per session.

    Chunk validation runs here too. If a chunk is malformed the app should
    fail at startup with a clear message, not serve a degraded answer.
    """
    validate_all(ALL_CHUNKS)
    store = SepsisVectorStore()
    store.add_chunks(ALL_CHUNKS)
    retriever = HybridRetriever(store)
    return SepsisRAGPipeline(retriever, anthropic_api_key=api_key)


def get_api_key() -> str | None:
    """Environment variable first, then Streamlit secrets for deployment."""
    key = os.environ.get("ANTHROPIC_API_KEY")
    if key:
        return key
    try:
        return st.secrets["ANTHROPIC_API_KEY"]
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------

st.title("Sepsis Clinical Reference")
st.caption("Surviving Sepsis Campaign 2026 · ESICM / SCCM joint guidelines")

# Non-dismissable. This is the condition under which the tool may be used.
st.error(
    "**NOT CLINICALLY REVIEWED.** Content was extracted from the published "
    "guideline and cross-checked against the source page images, but has not "
    "been reviewed by a physician. Verify every answer against the source "
    "before acting on it."
)

st.info(
    "**This system has no patient data.** It answers what the guideline says. "
    "It cannot judge whether a particular patient's management is appropriate — "
    "that needs bedside assessment. Questions like *\"are these doses right?\"* "
    "will get the relevant threshold and an explicit statement that the "
    "individual case cannot be assessed from here."
)


# ---------------------------------------------------------------------------
# API key
# ---------------------------------------------------------------------------

api_key = get_api_key()
if not api_key:
    st.warning("ANTHROPIC_API_KEY is not set.")
    st.code("set ANTHROPIC_API_KEY=your_key_here\nstreamlit run app.py", language="bat")
    st.stop()

try:
    pipeline = build_pipeline(api_key)
except Exception as e:
    st.error(f"Failed to start: {e}")
    st.stop()


# ---------------------------------------------------------------------------
# Example questions — the physician's own phrasing
# ---------------------------------------------------------------------------

EXAMPLES = [
    "Time to antibiotics?",
    "Are we giving the right amounts of fluids?",
    "What MAP should I target in a 72-year-old?",
    "At what glucose level should I start insulin?",
    "Can I use qSOFA to detect deterioration in the ICU?",
    "When should I have the goals of care conversation?",
]

if "question" not in st.session_state:
    st.session_state.question = ""

with st.expander("Example questions"):
    st.caption(
        "Phrased the way physicians actually ask, taken from the review "
        "questionnaire response."
    )
    cols = st.columns(2)
    for i, ex in enumerate(EXAMPLES):
        if cols[i % 2].button(ex, key=f"ex{i}", use_container_width=True):
            st.session_state.question = ex


# ---------------------------------------------------------------------------
# Query
# ---------------------------------------------------------------------------

question = st.text_input(
    "Question",
    value=st.session_state.question,
    placeholder="e.g. What is the first-line vasopressor in septic shock?",
    label_visibility="collapsed",
)

ask = st.button("Ask", type="primary", use_container_width=True)

if ask and not question.strip():
    st.warning("Enter a question first.")

if question.strip() and ask:
    with st.spinner("Searching the guideline…"):
        try:
            result = pipeline.ask(question)
        except Exception as e:
            st.error(f"Query failed: {e}")
            st.stop()

    st.divider()

    # --- retrieval weakness, shown BEFORE the answer ---
    # If the physician reads a confident-looking answer first and only then
    # learns the retrieval was weak, the warning has already been discounted.
    if result.get("low_relevance_retrieval"):
        st.warning(
            "**Weak match.** Nothing in the knowledge base scored as a strong "
            "match for this question. Either the guideline does not cover it, "
            "or retrieval missed it. Check the sources below before relying on "
            "this answer."
        )

    st.markdown(result["answer"])

    # --- evidence gaps and setting limits ---
    gaps = result.get("evidence_gaps") or []
    if gaps:
        st.divider()
        st.subheader("Scope and evidence limits")
        st.caption(
            "Recorded against the source material — a tool validated in one "
            "setting is not automatically valid in another."
        )
        for g in gaps:
            st.warning(g)

    # --- sources ---
    sources = result.get("sources") or []
    if sources:
        st.divider()
        st.subheader("Sources")

        seen = set()
        for s in sources:
            key = (s.get("source_name"), s.get("statement_number"))
            if key in seen:
                continue
            seen.add(key)

            stmt = s.get("statement_number")
            label = f"Statement {stmt}" if stmt else "Supporting source"
            strength = (s.get("recommendation_strength") or "").replace("_", " ")
            setting = (s.get("applicable_setting") or "").replace("_", " ")

            with st.container(border=True):
                st.markdown(f"**{label}** — {s.get('source_name')}")
                meta_bits = [b for b in (strength, setting) if b and b != "not applicable"]
                if meta_bits:
                    st.caption(" · ".join(meta_bits))
                if s.get("source_url"):
                    st.markdown(f"[Open source]({s['source_url']})")

    # --- retrieval detail, collapsed ---
    debug = result.get("retrieval_debug") or []
    if debug:
        with st.expander("Retrieval detail"):
            st.caption(
                "How each chunk was found. 'via keyword' means it was reached "
                "by the independent keyword path, not by embedding similarity."
            )
            for r in debug:
                sem = r.get("semantic_score")
                sem_str = f"{sem}" if sem is not None else "n/a"
                weak = " ⚠️ weak" if r.get("low_relevance") else ""
                st.text(
                    f"{r['metadata']['chunk_id']}\n"
                    f"   semantic={sem_str}  keyword_hits={r.get('keyword_hits', 0)}  "
                    f"final={r['final_score']}  [via {r.get('matched_by')}]{weak}"
                )


# ---------------------------------------------------------------------------
# Footer — coverage and limits
# ---------------------------------------------------------------------------

st.divider()

cov = coverage_report()
c1, c2 = st.columns(2)
c1.metric("SSC 2026 statements", f"{cov['ssc_statements_present']}/{cov['ssc_statements_expected']}")
c2.metric("Total entries", cov["total_chunks"])

with st.expander("What this covers, and what it does not"):
    st.markdown(
        """
**Covers** — all 129 numbered statements of SSC 2026 across its eight domains:
screening and early management, infection, haemodynamics, respiratory support,
adjunctive therapies, goals of care, transitions of care, and long-term outcomes.

**Does not cover**

- **Rationale.** The statements are here; the reasoning behind them lives in the
  narrative text of the guideline, which is not yet indexed. Questions asking
  *why* a recommendation exists will not be well answered.
- **Adults only.** SSC 2026 is an adult guideline. Paediatric questions are
  refused rather than extrapolated.
- **Procedural detail.** For example, the guideline says when to consider
  veno-venous ECMO in severe ARDS; it does not give flow rates, cannulation
  strategy, or weaning criteria. Those are outside this knowledge base.

**OCR corrections.** Table 1 of the guideline is published as images and was
read by OCR. Seven values were misread and corrected against the source page
images — three of them comparison operators, where the digits were right and
the operator was wrong (`=180` where the source shows `≥180`). Every correction
is recorded and is stated in the answer whenever an affected statement is used.
        """
    )

st.caption(
    "Personal, non-commercial project. No patient data is stored or processed. "
    "Answers are generated from retrieved guideline text; always verify at source."
)
