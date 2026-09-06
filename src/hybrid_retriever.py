"""
Hybrid retrieval: semantic similarity + exact keyword matching.

WHY: embeddings are good at meaning but unreliable for exact numbers
(doses, thresholds, mmHg values). Neither reference project reviewed
(Ahmed Hany's, Amalendu Ranjan's) implemented hybrid retrieval — for
dose-sensitive clinical content it is not optional.

BUGS FIXED in this version (found during testing):
1. Short but critical clinical abbreviations (MAP, GCS, ICU, SOFA) were
   dropped because the word filter required 5+ characters.
2. Bare numbers ("GCS < 15") were dropped — only number+unit was captured.
3. Common English words ("within", "above", "target") were treated as
   clinical keywords, diluting match quality.

NOTE: this module deliberately does NOT import the vector store at module
level, so keyword logic can be unit-tested without chromadb installed.
"""

import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # avoids requiring chromadb just to test keyword logic
    from src.vector_store import SepsisVectorStore


# Clinical abbreviations that are short but must never be dropped.
CLINICAL_ABBREVIATIONS = {
    "MAP", "GCS", "SOFA", "qSOFA", "ICU", "PICU", "NICU", "CCU",
    "ECMO", "ARDS", "CRRT", "IABP", "VAD", "CVP", "SBP", "DBP",
    "HR", "RR", "IV", "PO", "IM",
}

# Common words that look like keywords but carry no clinical specificity.
STOPWORDS = {
    "about", "above", "after", "against", "already", "although", "among",
    "another", "because", "before", "being", "below", "between", "could",
    "during", "every", "first", "following", "given", "should", "since",
    "starting", "still", "target", "these", "third", "those", "threshold",
    "thresholds", "under", "until", "using", "value", "values", "what",
    "when", "where", "which", "while", "within", "would", "patient",
    "patients", "recommend", "recommended", "recommendation",
}


def extract_query_keywords(query: str) -> list[str]:
    """
    Extract clinically meaningful tokens for exact matching:
      - number + unit  (e.g. "30 mL/kg", "65 mmHg", "2 mmol/L")
      - bare numbers   (e.g. the 15 in "GCS < 15")
      - clinical abbreviations (MAP, GCS, SOFA...) regardless of length
      - substantive words 5+ chars, minus stopwords
    """
    keywords = []

    # 1. number + unit
    keywords += re.findall(
        r"\d+\.?\d*\s*(?:mL/kg|ml/kg|mmHg|mmol/L|mcg/kg/min|mg/kg|mg|mEq|hours?|hrs?|min)",
        query,
        re.IGNORECASE,
    )

    # 2. bare numbers (important for scores: GCS < 15, SOFA >= 2)
    keywords += re.findall(r"\b\d+\.?\d*\b", query)

    # 3. clinical abbreviations — case-insensitive match, canonical case output
    upper_query = query.upper()
    for abbr in CLINICAL_ABBREVIATIONS:
        if re.search(rf"\b{re.escape(abbr.upper())}\b", upper_query):
            keywords.append(abbr)

    # 4. substantive words
    for word in re.findall(r"[A-Za-z][A-Za-z\-]{4,}", query):
        if word.lower() not in STOPWORDS:
            keywords.append(word)

    # dedupe, preserve nothing about order (order is irrelevant for matching)
    return list({k.strip() for k in keywords if k.strip()})


class HybridRetriever:
    # Below this final score, a result is more likely to be noise than a real
    # match. Found empirically: the question "Can we detect it early?" returned
    # source-control and enteral-nutrition chunks at 0.41 and 0.31 — both
    # irrelevant — because the word "early" appears in them. Passing those to
    # the LLM as context invites a confidently wrong answer built on unrelated
    # material.
    #
    # Results below the threshold are still returned (the caller may want to
    # see them) but flagged as low_relevance so the pipeline can warn.
    LOW_RELEVANCE_THRESHOLD = 0.45

    def __init__(self, vector_store: "SepsisVectorStore"):
        self.vector_store = vector_store
        self._keyword_rarity: dict[str, float] | None = None

    def _build_rarity_index(self) -> dict[str, float]:
        """
        Weight each keyword by how rare it is in the collection.

        NOTE ON EFFECTIVENESS: in this collection most keywords are already
        near-unique, so rarity alone produces almost no ranking signal —
        measured, not assumed: 'starches', 'probiotics' and 'sepsis' all came
        out at the same weight. Rarity is kept because it protects against a
        genuinely common term dominating, but the discriminating factor here
        is MATCH QUALITY, handled in _keyword_score below.
        """
        try:
            everything = self.vector_store.get_all()
            metas = everything.get("metadatas") or []
        except Exception:
            return {}

        total = len(metas) or 1
        counts: dict[str, int] = {}
        for meta in metas:
            for k in {k.strip().lower() for k in meta.get("keywords", "").split(",") if k.strip()}:
                counts[k] = counts.get(k, 0) + 1

        return {k: min(total / c, 8.0) for k, c in counts.items()}

    @staticmethod
    def _normalise(term: str) -> str:
        """
        Fold trivial morphological variants so they match.

        Deliberately minimal — not a stemmer. It only strips a plural 's'
        (and 'es' after s/x/z/ch/sh), because that single case caused real
        misses: a question about "beta-blockers" scored only a weak substring
        match against the keyword "beta-blocker", and "starches" would not
        match "starch". Anything more aggressive risks collapsing distinct
        clinical terms into each other, which is worse than missing a match.
        """
        t = term.strip().lower()
        if len(t) > 4:
            if t.endswith("es") and t[:-2].endswith(("s", "x", "z", "ch", "sh")):
                return t[:-2]
            if t.endswith("s") and not t.endswith("ss"):
                return t[:-1]
        return t

    def _keyword_score(self, query_keywords: list[str], meta: dict) -> tuple[int, float]:
        """
        Score a chunk's keyword match, distinguishing HOW it matched.

        Match quality matters more than match count. A query for "starches"
        against a chunk whose keyword list literally contains "starches" is a
        different kind of evidence from the same query brushing against
        "fluid resuscitation" via substring overlap.

        Three tiers, each calibrated against a failure it fixes:
          exact     — terms equal after plural folding      (decisive)
          contained — query term is a whole word inside a keyword
          partial   — substring overlap without a word boundary  (weak)

        The exact tier is weighted far above the others on purpose. Without
        that gap, "Can I use starches for fluid resuscitation?" ranked the
        fluid-resuscitation chunks above statement 46 — the one chunk that
        answers it — because two weak matches outscored one decisive match.
        """
        chunk_keywords = [
            k.strip().lower()
            for k in meta.get("keywords", "").split(",")
            if k.strip()
        ]

        rarity = self._keyword_rarity or {}

        hits = 0
        score = 0.0

        for qk in query_keywords:
            qn = self._normalise(qk)
            best_tier = 0.0
            best_kw = None

            for ck in chunk_keywords:
                cn = self._normalise(ck)

                if qn == cn:
                    tier = 1.0
                elif f" {qn} " in f" {cn} " or f" {qk} " in f" {ck} ":
                    tier = 0.35
                elif qn in cn or cn in qn:
                    tier = 0.10
                else:
                    continue

                if tier > best_tier:
                    best_tier, best_kw = tier, ck

            if best_tier:
                hits += 1
                weight = rarity.get(best_kw, 1.0) / 8.0   # 0..1
                score += best_tier * (0.5 + 0.5 * weight)

        boost = min(score * 0.22, 0.30)
        return hits, boost

    def retrieve(
        self,
        query: str,
        n_results: int = 5,
        where: dict | None = None,
        extra_keywords: list[str] | None = None,
    ) -> list[dict]:
        """
        True hybrid retrieval: TWO INDEPENDENT search paths, merged.

        `query` must be English. extract_query_keywords() only sees [A-Za-z]
        words and the embedding model is English-only, so an Arabic question
        gives BOTH paths nothing to work with — the glucose/insulin chunk sat
        in the collection while an Arabic question about it returned "weak
        match". src/query_normalizer.py rewrites every question to English
        before it reaches here, and passes its canonical guideline terms as
        `extra_keywords` so the keyword path gets vocabulary the regex
        extractor could never derive from dialect.

        An earlier version ran semantic search first and used keywords only to
        re-rank those results. That silently caps what keywords can do: if a
        chunk does not make the semantic shortlist, no amount of keyword
        matching can reach it.

        This was not hypothetical. The question "Can we detect it early?" has
        two content words and a pronoun. Its embedding is weak, so the
        screening chunks (SSC statement 4, the SCREEN trial, the SOFA scope
        note) never entered the semantic top-8 — even after their keywords
        were fixed to include "detect" and "early detection". The system
        answered "I don't have this" while the content sat in the collection.

        Now keyword matching scans the whole collection independently and the
        two result sets are merged.
        """
        query_keywords = list({
            kw.strip().lower()
            for kw in extract_query_keywords(query) + list(extra_keywords or [])
            if kw and kw.strip()
        })

        # Built once, on first use — needs the collection, which is not
        # available at construction time.
        if self._keyword_rarity is None:
            self._keyword_rarity = self._build_rarity_index()

        # ---- PATH A: semantic ----
        semantic_results = self.vector_store.semantic_search(
            query, n_results=n_results * 2, where=where
        )
        docs = semantic_results["documents"][0]
        metas = semantic_results["metadatas"][0]
        distances = semantic_results["distances"][0]

        merged: dict[str, dict] = {}

        for doc, meta, distance in zip(docs, metas, distances):
            semantic_score = 1 - distance  # cosine distance -> similarity
            hits, boost = self._keyword_score(query_keywords, meta)
            cid = meta.get("chunk_id", doc[:40])
            merged[cid] = {
                "content": doc,
                "metadata": meta,
                "semantic_score": round(semantic_score, 3),
                "keyword_boost": round(boost, 3),
                "keyword_hits": hits,
                "final_score": round(semantic_score + boost, 3),
                "matched_by": "semantic",
            }

        # ---- PATH B: keyword, across the entire collection ----
        if query_keywords:
            try:
                everything = self.vector_store.get_all()
                all_docs = everything.get("documents") or []
                all_metas = everything.get("metadatas") or []

                for doc, meta in zip(all_docs, all_metas):
                    cid = meta.get("chunk_id", doc[:40])
                    if cid in merged:
                        continue  # already found semantically

                    hits, boost = self._keyword_score(query_keywords, meta)
                    if hits == 0:
                        continue

                    # No semantic score exists for these — they never entered
                    # the semantic shortlist. Score them on match quality.
                    # Using `boost` directly (not a fixed base + boost) keeps
                    # the tiers visible: capping everything at one value made
                    # an exact match on the decisive term tie with two loose
                    # substring matches, and collection order broke the tie.
                    keyword_only_score = min(0.25 + boost * 1.4, 0.62)

                    merged[cid] = {
                        "content": doc,
                        "metadata": meta,
                        "semantic_score": None,     # not computed for this path
                        "keyword_boost": round(boost, 3),
                        "keyword_hits": hits,
                        "final_score": round(keyword_only_score, 3),
                        "matched_by": "keyword",
                    }
            except Exception as e:
                # Retrieval must degrade, not fail. If the collection scan
                # breaks, semantic results still stand — but say so, because
                # silent degradation here looks identical to "no such content".
                print(f"[WARN] Keyword search path failed, using semantic only: {e}")

        results = sorted(merged.values(), key=lambda x: x["final_score"], reverse=True)

        for r in results:
            r["low_relevance"] = r["final_score"] < self.LOW_RELEVANCE_THRESHOLD

        return results[:n_results]
