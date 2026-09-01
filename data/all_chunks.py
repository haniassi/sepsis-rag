"""
Unified chunk loader
====================

Combines every chunk file into one collection and verifies coverage on import.

Why a loader rather than one large file: the chunks are split across four
modules by section for readability, but every consumer wants a single list.
Splitting the load from the definitions also gives one place to check that
statement coverage is what it claims to be.
"""

from data.ssc2026_chunks import CHUNKS as _p1
from data.ssc2026_chunks_part2 import CHUNKS_PART2 as _p2
from data.ssc2026_chunks_part3 import CHUNKS_PART3 as _p3
from data.ssc2026_chunks_part4 import CHUNKS_PART4 as _p4

ALL_CHUNKS = _p1 + _p2 + _p3 + _p4

# SSC 2026 contains 129 numbered statements.
EXPECTED_STATEMENTS = 129


def coverage_report() -> dict:
    """
    Report which SSC statements are present, and flag duplicate chunk ids.

    A duplicate id is a real hazard: ChromaDB upserts by id, so two chunks
    sharing one id means the second silently overwrites the first and the
    collection ends up smaller than the source list with no error raised.
    """
    numbered = [c.statement_number for c in ALL_CHUNKS if c.statement_number]
    present = sorted(set(numbered))
    missing = [n for n in range(1, EXPECTED_STATEMENTS + 1) if n not in present]

    ids = [c.chunk_id for c in ALL_CHUNKS]
    duplicate_ids = sorted({i for i in ids if ids.count(i) > 1})
    duplicate_statements = sorted({n for n in numbered if numbered.count(n) > 1})

    return {
        "total_chunks": len(ALL_CHUNKS),
        "ssc_statements_present": len(present),
        "ssc_statements_expected": EXPECTED_STATEMENTS,
        "missing_statements": missing,
        "duplicate_chunk_ids": duplicate_ids,
        "duplicate_statement_numbers": duplicate_statements,
        "supporting_sources": len(ALL_CHUNKS) - len(numbered),
    }


def print_coverage() -> None:
    r = coverage_report()
    print(f"Chunks loaded            : {r['total_chunks']}")
    print(f"SSC 2026 statements      : {r['ssc_statements_present']}/{r['ssc_statements_expected']}")
    print(f"Non-SSC supporting chunks: {r['supporting_sources']}")

    if r["missing_statements"]:
        print(f"[!] Missing statements   : {r['missing_statements']}")
    if r["duplicate_chunk_ids"]:
        print(f"[!] DUPLICATE chunk ids  : {r['duplicate_chunk_ids']}")
        print("    These would silently overwrite each other in the vector store.")
    if r["duplicate_statement_numbers"]:
        print(f"[i] Statements covered by more than one chunk: {r['duplicate_statement_numbers']}")


# Fail loudly at import time on the one error that cannot be tolerated.
_ids = [c.chunk_id for c in ALL_CHUNKS]
_dupes = {i for i in _ids if _ids.count(i) > 1}
if _dupes:
    raise ValueError(
        f"Duplicate chunk_id(s) found: {sorted(_dupes)}. "
        "ChromaDB upserts by id, so duplicates silently discard content. "
        "Fix the ids before loading."
    )
