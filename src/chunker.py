"""
Chunk validation gate.

DESIGN DECISION: we do NOT use naive fixed-size chunking (e.g. 500 chars /
100 overlap). That approach can split a dosing table or an algorithm step
mid-sentence, which is unacceptable for clinical content. Chunks are defined
as complete clinical units by a human (you + reviewing physicians).

This module is the gate that stops an incomplete or unsafe chunk from ever
reaching the vector store.
"""

from src.schema import ProtocolChunk, ReviewStatus, ChunkType


class ChunkValidationError(Exception):
    pass


def validate_chunk(chunk: ProtocolChunk) -> list[str]:
    """
    Returns a list of warnings. Raises ChunkValidationError on hard failures.
    Hard failures = missing traceability. Warnings = unreviewed content.
    """
    errors = []
    warnings = []

    # --- HARD FAILURES (block ingestion) ---
    if not chunk.content or len(chunk.content.strip()) < 20:
        errors.append("Content is empty or too short to be a meaningful clinical unit.")

    if not chunk.source_name:
        errors.append("Missing source_name — every chunk must be traceable.")

    if not chunk.source_url:
        errors.append("Missing source_url — the doctor must be able to verify at source.")

    if chunk.contains_dose_or_threshold and not chunk.keywords:
        errors.append(
            "Chunk contains a dose/threshold but has no keywords for hybrid "
            "(exact-match) retrieval. Semantic search alone is unreliable for numbers."
        )

    if chunk.chunk_type == ChunkType.SCREENING_TOOL and not chunk.evidence_gap_note:
        errors.append(
            "Screening tools MUST carry an evidence_gap_note stating where they are "
            "and are NOT validated (e.g. ward vs ICU). Presenting a screening tool "
            "without its validated setting is a patient-safety risk."
        )

    # --- WARNINGS (allowed, but must be visible) ---
    if chunk.review_status == ReviewStatus.UNREVIEWED_PLACEHOLDER:
        warnings.append(
            f"Chunk '{chunk.chunk_id}' is UNREVIEWED_PLACEHOLDER — not physician-approved."
        )

    if chunk.review_status == ReviewStatus.EXTRACTION_VERIFIED:
        warnings.append(
            f"Chunk '{chunk.chunk_id}' is EXTRACTION_VERIFIED — checked against the "
            f"source document but NOT yet clinically reviewed."
        )

    if chunk.review_status == ReviewStatus.PHYSICIAN_REVIEWED and not chunk.reviewing_physician:
        errors.append(
            "Chunk is marked PHYSICIAN_REVIEWED but no reviewing_physician is named. "
            "Review attribution is mandatory."
        )

    if chunk.review_status == ReviewStatus.PHYSICIAN_REVIEWED and not chunk.last_reviewed_date:
        errors.append(
            "Chunk is marked PHYSICIAN_REVIEWED but has no last_reviewed_date. "
            "A review without a date cannot be audited against guideline updates."
        )

    if errors:
        raise ChunkValidationError(
            f"Chunk '{chunk.chunk_id}' failed validation:\n"
            + "\n".join(f"  - {e}" for e in errors)
        )

    return warnings


def validate_all(chunks: list[ProtocolChunk]) -> list[ProtocolChunk]:
    all_warnings = []
    for chunk in chunks:
        all_warnings.extend(validate_chunk(chunk))

    if all_warnings:
        # Printing one identical line per chunk buries everything else. Group
        # by warning type instead: the count is the information, not 49 repeats.
        from collections import Counter

        def kind(w: str) -> str:
            if "UNREVIEWED_PLACEHOLDER" in w:
                return "UNREVIEWED_PLACEHOLDER — not physician-approved"
            if "EXTRACTION_VERIFIED" in w:
                return "EXTRACTION_VERIFIED — checked against source, not clinically reviewed"
            return w

        print()
        for label, count in Counter(kind(w) for w in all_warnings).most_common():
            print(f"[!] {count} chunk(s): {label}")

    print(f"\n[OK] {len(chunks)} chunks passed validation.")
    return chunks
