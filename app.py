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
from src.rag_pipeline import SepsisRAGPipeline, bidi_safe
from src.voice import transcribe, speakable, detect_language
from src.query_normalizer import normalize_query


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


def get_openai_key() -> str | None:
    """
    Key for Whisper transcription. Optional — the app works without it,
    text input just becomes the only route in. Voice is an addition, not a
    dependency, and a missing key should degrade the feature rather than
    break the tool.
    """
    key = os.environ.get("OPENAI_API_KEY")
    if key:
        return key
    try:
        return st.secrets["OPENAI_API_KEY"]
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
# Query normalization — one funnel for every language
# ---------------------------------------------------------------------------
#
# Every question, typed or spoken, Arabic or English or mixed, is rewritten to
# guideline English before retrieval (src/query_normalizer.py). The physician
# always sees that rewrite: for voice, BEFORE pressing Ask; for text, under
# the answer. A wrong reading must be visible, never silent.

def normalized_for(text: str):
    """
    Normalize once per distinct text.

    Streamlit reruns this whole script on every click. Without the cache the
    same question would be sent to the model on every rerun — paid for and
    waited for each time, for an identical result.
    """
    cache = st.session_state.setdefault("_nq_cache", {})
    if text not in cache:
        cache[text] = normalize_query(text, client=pipeline.client)
    return cache[text]


def show_normalization(nqd: dict, *, before_ask: bool) -> None:
    """Show the English reading, any flagged ambiguity, and fallback state."""
    if before_ask:
        st.markdown(f"**Will search for:** {nqd['english_query']}")
    else:
        st.caption(f"Searched as: {nqd['english_query']}")
    for a in nqd.get("ambiguities") or []:
        st.warning(f"Check before relying on the answer: {a}")
    if nqd.get("used_fallback"):
        st.warning(
            "The translation service was unavailable, so a dictionary fallback "
            "was used. Read the English line carefully — it may be incomplete."
        )


def log_query(nqd: dict) -> None:
    """
    Append the normalization to logs/queries.jsonl.

    This is how the dialect glossary grows from what physicians actually say,
    rather than from guesses. Local only: Streamlit Cloud's disk is wiped on
    every redeploy. Written as UTF-8 explicitly — on Windows the default
    encoding would corrupt the Arabic. Never allowed to break the app.
    """
    try:
        import json, datetime, pathlib
        path = pathlib.Path("logs") / "queries.jsonl"
        path.parent.mkdir(exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(
                {"t": datetime.datetime.now().isoformat(timespec="seconds"), **nqd},
                ensure_ascii=False,
            ) + "\n")
    except Exception:
        pass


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
    "شكثر السكر لازم يكون عشان نبدي إنسولين؟",
    "شنو الـ MAP target في الصدمة الإنتانية؟",
]

if "question" not in st.session_state:
    st.session_state.question = ""

# The last answer, kept so it survives reruns triggered by other buttons.
if "result" not in st.session_state:
    st.session_state.result = None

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
# Query — voice or text
# ---------------------------------------------------------------------------

tab_voice, tab_text = st.tabs(["🎙️ Voice", "⌨️ Type"])

# Transcript persists across reruns so the physician can edit it before asking.
if "transcript" not in st.session_state:
    st.session_state.transcript = ""

with tab_voice:
    openai_key = get_openai_key()

    if not openai_key:
        st.warning(
            "Voice input needs an OpenAI API key for transcription (Whisper). "
            "Set OPENAI_API_KEY, or use the Type tab."
        )
    else:
        st.caption(
            "Record your question, then check the transcript before asking."
        )

        # LANGUAGE IS CHOSEN, NOT GUESSED.
        #
        # This started as auto-detect, on the reasoning that a physician might
        # switch languages mid-sentence. In testing, a question spoken in
        # clear English was classified as Arabic and transcribed into
        # meaningless Arabic words — the audio was never understood at all.
        #
        # Whisper's language detection uses only the first seconds of audio
        # and misfires on short clips, accented speech, and clinical terms.
        # Once it picks the wrong language the transcript is unrecoverable.
        #
        # English stays the default because most ICU speech here is Arabic
        # WITH English clinical terms, and Whisper set to English handles that
        # mix better than the reverse. Retrieval is no longer the reason: an
        # Arabic transcript is rewritten to guideline English before search
        # (src/query_normalizer.py), and the physician sees that rewrite
        # below the transcript before asking.
        lang_choice = st.radio(
            "Language",
            options=["English", "العربية", "Auto-detect"],
            index=0,
            horizontal=True,
            help=(
                "Pick the language you will speak. Arabic and English both "
                "retrieve correctly — the question is rewritten to guideline "
                "English before search, and you will see that rewrite before "
                "asking. Auto-detect can misclassify short clips."
            ),
        )
        lang_hint = {"English": "en", "العربية": "ar", "Auto-detect": None}[lang_choice]

        if lang_hint == "ar":
            st.caption(
                "الأسئلة العربية تُعاد صياغتها بالإنجليزية قبل البحث — "
                "ستظهر لك الصياغة تحت النص قبل أن تسأل، وتأتيك الإجابة بالعربية."
            )

        audio = st.audio_input("Record", label_visibility="collapsed")

        if audio is not None:
            audio_bytes = audio.getvalue()

            # Only transcribe when the recording actually changed. Streamlit
            # reruns the whole script on every interaction; without this guard
            # the same clip would be sent to Whisper repeatedly, costing money
            # and time for no reason.
            #
            # The fingerprint hashes CONTENT, not just length. Using length
            # alone collides: two different short questions can produce
            # byte-identical sizes, and the physician would then see the
            # transcript of their PREVIOUS question while believing it was the
            # new one — and get an answer to a question they did not ask.
            #
            # The chosen language is part of the fingerprint, so switching
            # language re-transcribes the same clip instead of showing the
            # stale result from the wrong language.
            import hashlib
            fingerprint = hashlib.sha256(audio_bytes).hexdigest() + f":{lang_hint}"
            if st.session_state.get("last_audio") != fingerprint:
                with st.spinner("Transcribing…"):
                    result = transcribe(audio_bytes, openai_key, language_hint=lang_hint)

                st.session_state.last_audio = fingerprint

                if result.ok:
                    st.session_state.transcript = result.text
                    if result.language:
                        st.caption(f"Detected language: {result.language}")
                else:
                    st.error(result.error)

        if st.session_state.transcript:
            # Editable, not read-only. Transcription is good, not perfect, and
            # a misheard drug name should be fixable in two seconds rather than
            # forcing a re-record.
            st.session_state.transcript = st.text_area(
                "Transcript — edit if anything was misheard",
                value=st.session_state.transcript,
                height=100,
            )

            # THE CONFIRMATION GATE. Two lines are checked by a human before
            # anything is retrieved: what was heard, and what will be searched.
            # In a loud room either one can be wrong; both are visible here,
            # and voice never submits on its own.
            if st.session_state.transcript.strip():
                try:
                    with st.spinner("Reading the question…"):
                        nq_preview = normalized_for(st.session_state.transcript)
                    show_normalization(nq_preview.to_dict(), before_ask=True)
                except Exception as e:
                    st.warning(f"Could not prepare the English reading: {e}")

    voice_ask = st.button(
        "Ask",
        type="primary",
        use_container_width=True,
        key="voice_ask",
        disabled=not st.session_state.transcript.strip(),
    )

with tab_text:
    typed = st.text_input(
        "Question",
        value=st.session_state.question,
        placeholder="e.g. What is the first-line vasopressor in septic shock?",
        label_visibility="collapsed",
    )
    text_ask = st.button("Ask", type="primary", use_container_width=True, key="text_ask")

# Whichever tab was used, the pipeline sees a plain question string.
if voice_ask and st.session_state.transcript.strip():
    question, ask = st.session_state.transcript, True
elif text_ask:
    question, ask = typed, True
else:
    question, ask = typed, False

if ask and not question.strip():
    st.warning("Enter a question first.")

# Run the query and STORE the result, rather than rendering inside the
# `if ask:` block.
#
# WHY THIS MATTERS — a real bug this fixes:
# In Streamlit a button returns True only on the single rerun that follows
# the click. Rendering the answer inside `if ask:` means that the moment the
# physician clicks any other button — Listen, for instance — `ask` is False,
# the whole block is skipped, and the answer vanishes from the page along
# with the button they just pressed. A button nested inside another button's
# block can never do anything.
#
# Keeping the result in session_state lets the answer persist across reruns,
# so secondary actions on it actually work.
if question.strip() and ask:
    with st.spinner("Searching the guideline…"):
        try:
            # Same object the physician saw in the voice preview (cached), or
            # a fresh one for typed text — either way the pipeline searches
            # the English reading, never the raw text.
            nq = normalized_for(question)
            st.session_state.result = pipeline.ask(question, normalized=nq)
            st.session_state.asked_question = question
            log_query(st.session_state.result.get("normalized_query") or {})
        except Exception as e:
            st.session_state.result = None
            st.error(f"Query failed: {e}")
            st.stop()

result = st.session_state.get("result")

if result:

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

    # bidi_safe() wraps every threshold in a left-to-right isolate. Without
    # it the first Arabic answer rendered the OCR note's ">=180" as "180=<".
    st.markdown(bidi_safe(result["answer"]))

    # --- what was actually searched ---
    # For typed questions this is the first time the physician sees the
    # English reading. If the reading is wrong, the answer is answering a
    # different question — and that must be visible right under it.
    nqd = result.get("normalized_query")
    if nqd and nqd.get("english_query") != nqd.get("original"):
        show_normalization(nqd, before_ask=False)

    # --- spoken answer ---
    # Generated only on request, not automatically. Auto-playing audio in a
    # clinical setting is intrusive, and the physician usually wants to read
    # the numbers anyway. The button is for when their hands are occupied.
    #
    # The text is passed through speakable() first, which expands >= into
    # "greater than or equal to". A speech engine reading the raw symbol may
    # drop it entirely, turning a threshold into a target — and unlike text,
    # a spoken number cannot be re-read.
    if st.button("🔊 Listen to this answer", key="tts_btn"):
        try:
            from gtts import gTTS
            import io

            # Speak a fixed-shape summary, not the written answer.
            #
            # The written answer is for the eye: headings, sources, notes.
            # Trimming it still ran to 44 seconds. The physician asked for
            # exactly this shape instead — statement, population, threshold,
            # strength — which only a rewrite can produce from variable text.
            # The "not clinically reviewed" caveat is NOT spoken: it is on
            # the screen banner and in every written answer already.
            with st.spinner("Preparing audio…"):
                spoken = speakable(pipeline.spoken_summary(result["answer"]))

            # gTTS has a practical length limit, and long audio is not useful
            # at the bedside anyway.
            #
            # HOW IT TRUNCATES MATTERS. A naive cut produced:
            #   "...target MAP greater than or equal to 65 millimetres of m"
            # — a number severed from its unit. On screen that is obvious; in
            # audio the physician hears "65 millimetres of m" and has nothing
            # to re-read. Cut only at a sentence end, and if none is found in
            # range, do not truncate at all — say the answer is on screen.
            LIMIT = 2000
            if len(spoken) > LIMIT:
                cut = spoken[:LIMIT]
                last_stop = max(cut.rfind(". "), cut.rfind(".\n"), cut.rfind("? "))
                if last_stop > LIMIT // 3:
                    spoken = cut[: last_stop + 1] + \
                             " The rest of the answer is on screen."
                else:
                    spoken = (
                        "This answer is too long to read aloud safely. "
                        "Please read it on screen — it contains clinical values "
                        "that should not be heard in fragments."
                    )

            # The voice follows the language of what is being spoken, not the
            # language selected for recording. An Arabic answer read by the
            # English voice — which is what happened in testing — is
            # unintelligible.
            tts_lang = detect_language(spoken)

            buf = io.BytesIO()
            gTTS(text=spoken, lang=tts_lang, slow=False).write_to_fp(buf)
            buf.seek(0)
            st.audio(buf, format="audio/mp3")

        except ImportError:
            st.info("Spoken output needs gTTS. Run: pip install gTTS")
        except Exception as e:
            # Never let a TTS failure hide the answer, which is already on screen.
            st.warning(f"Could not generate audio: {e}")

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
