"""
OCR Verification Helper  (v2 — rebuilt)
========================================

Run AFTER extract_ssc2026.py.

WHY v2 EXISTS
-------------
v1 reported "27 values to verify" and gave a false sense of completeness.
Systematic comparison of the OCR output against the source page images
proved v1 was missing critical values. Every gap below was confirmed against
the actual document, not assumed:

  BUG 1 — Plural time windows silently dropped.
          Pattern was  \\d+\\s*(?:hour|hr|h)\\b
          "1 hour" matched. "3 hours" did NOT, because \\b after "hour"
          fails when followed by "s".
          LOST: 3 hours (fluids), 6 hours (source control / ICU admission),
                12 hours (proning), 72 hours (enteral nutrition, goals of care).
          These are among the most safety-critical numbers in the guideline.

  BUG 2 — No pattern for cmH2O  -> plateau pressure 30 cmH2O lost.
  BUG 3 — No pattern for kg/m2  -> BMI > 30 kg/m2 lost.
  BUG 4 — No pattern for oxygenation ratios -> PaO2/FiO2 <200,
          SpO2/FiO2 <235 lost.
  BUG 5 — No pattern for pH     -> pH <=7.2 lost.
  BUG 6 — No pattern for named scores -> AKIN score 2 or 3 lost.
  BUG 7 — No pattern for IBW-qualified tidal volume ranges.
  BUG 8 — Ranges captured only their second number (90-92% -> "92%"),
          so an OCR error in the first number was invisible.

  MISCLASSIFICATION — "10 mmol/L" was labelled Lactate. In statement 92 it
  is the glucose equivalent of 180 mg/dL. Unit alone does not identify the
  analyte; labels below are hints, not diagnoses.

THE REAL FAILURE MODE
---------------------
Comparison-operator misreads, not digit misreads. Confirmed by comparing
OCR output against the page images:

    statement 66:  image  SpO2 >= 96      OCR read  "= 96"
    statement 92:  image  >=180 mg/dL     OCR read  "=180"
    statement 96:  image  pH <=7.2        OCR read  "<7.2"

The digits were correct in all three. The operator was wrong in all three.
">=180" and "=180" differ by one glyph and invert the recommendation:
a threshold that triggers becomes a condition that essentially never holds.

Every comparison operator is therefore surfaced separately and first.

USAGE
-----
    python verify_ocr.py      (from the folder containing ssc2026_output/)

OUTPUT
------
    ssc2026_output/NUMBERS_TO_VERIFY.txt
"""

import re
import sys
from pathlib import Path

# Windows writes console output with the system codepage (cp1252) by default.
# This script prints OCR text, which routinely contains characters cp1252
# cannot encode. Force UTF-8 so redirecting output to a file is safe.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


OUTPUT_DIR = Path("ssc2026_output")
OCR_FILE = OUTPUT_DIR / "tables_ocr.txt"


# ---------------------------------------------------------------------------
# PRIORITY 1 — comparison operators (the confirmed failure mode)
# ---------------------------------------------------------------------------

COMPARISON_PATTERN = r"[<>=≥≤]\s*\d+\.?\d*\s*[^\s]{0,12}"

# The symbol key graphics (filled/empty circles for strength and certainty)
# are OCR'd as junk like "(<3)" and "(<5)". Those are not clinical values.
# Filtering them keeps the operator list short enough that a physician will
# actually work through it — a list padded with noise gets abandoned.
# The filter is deliberately narrow: a bare 1-2 digit number immediately
# followed by ")" with no unit. Anything carrying a unit is kept.
SYMBOL_NOISE = re.compile(r"^[<>=≥≤]\s*\d{1,2}\)?[.,]?$")


# ---------------------------------------------------------------------------
# PRIORITY 2 — clinical values
#
# Note on \b: never place it directly after a letter that a plural "s" can
# follow. Use (?:s)? explicitly instead. That single mistake cost v1 every
# plural time window in the document.
# ---------------------------------------------------------------------------

PATTERNS = {
    # --- time windows (BUG 1: now handles singular AND plural) ---
    "Time — hours": r"\d+\.?\d*\s*(?:hours?|hrs?)(?![a-z])",
    "Time — minutes": r"\d+\.?\d*\s*(?:minutes?|mins?)(?![a-z])",
    "Time — days": r"\d+\.?\d*\s*days?(?![a-z])",

    # --- volume / dose ---
    "Volume — mL/kg": r"\d+\.?\d*\s*(?:–|-|—|to)?\s*\d*\.?\d*\s*m[lL]\s*/\s*kg(?:\s*IBW)?",
    "Dose — mg/dL": r"\d+\.?\d*\s*mg\s*/\s*d[lL]",
    "Dose — mg": r"\d+\.?\d*\s*mg(?![a-z/])",
    "Infusion — mcg/kg/min": r"\d+\.?\d*\s*(?:mcg|µg)\s*/\s*kg\s*/\s*min",

    # --- pressure ---
    "Pressure — mmHg": r"\d+\.?\d*\s*(?:–|-|—|to)?\s*\d*\.?\d*\s*mm\s*Hg",
    # BUG 2: OCR often loses the subscript, so H2O may appear as "HO", "H,O",
    # "H.O" or "HzO". Match all of them or the value is lost.
    "Pressure — cmH2O": r"\d+\.?\d*\s*cm\s*H\s*[2,.zZ]?\s*O",

    # --- labs ---
    "Lactate/glucose — mmol/L": r"\d+\.?\d*\s*mmol\s*/\s*L",
    # BUG 5
    "pH threshold": r"pH\s*[<>=≥≤]*\s*\d+\.?\d*",

    # --- oxygenation (BUG 4: subscripts are routinely mangled by OCR) ---
    "Oxygenation ratio": r"(?:Pa|Sp)O\s*[2,.zZ]?\s*/\s*FiO\s*[2,.zZ]?\s*(?:ratio)?\s*[<>=≥≤]*\s*\d+",
    "FiO2 / SpO2 target": r"(?:Fi|Sp|Sa)O\s*[2,.zZ]?\s*[<>=≥≤]*\s*\d+\.?\d*\s*%?",

    # --- body metrics (BUG 3) ---
    "BMI — kg/m2": r"BMI\s*[<>=≥≤]*\s*\d+\.?\d*\s*kg\s*/\s*m\s*[2?²]?",
    "Age — years": r"\d+\.?\d*\s*years?(?:\s*or\s*older)?",

    # --- ranges (BUG 8: capture BOTH numbers, not just the second) ---
    "Percentage range": r"\d+\.?\d*\s*(?:–|-|—|to)\s*\d+\.?\d*\s*%",
    "Percentage": r"(?<![-–—\d])\d+\.?\d*\s*%",
    "Numeric range": r"\d+\.?\d*\s*(?:–|-|—)\s*\d+\.?\d*(?!\s*%)",

    # --- named scores (BUG 6) ---
    "Clinical score": r"(?:AKIN|SOFA|qSOFA|GCS|APACHE|NEWS2?|MEWS|SIRS)\s*(?:score)?\s*[<>=≥≤]*\s*\d+(?:\s*or\s*\d+)?",
}


# ---------------------------------------------------------------------------
# OCR corruption signatures — confirmed against this document
# ---------------------------------------------------------------------------

CORRUPTION_SIGNS = [
    (r"\d+[oOlIiSsBzZ]\d+",
     "digit/letter confusion inside a number (O/0, l/1, S/5, B/8, z/2)"),
    (r"\d+\s*\.\s*\d+\s*\.\s*\d+",
     "multiple decimal points"),
    (r"[<>]\s*[<>]",
     "doubled comparison operator"),
    (r"(?:Pa|Sp|Sa|Fi)O\s*[,.zZ]",
     "mangled subscript in O2 term (PaO2/SpO2/FiO2 read with , . or z)"),
    (r"cm\s*H\s*[,.zZ]?\s*O",
     "H2O subscript — verify it reads cmH2O and not cmHO"),
    (r"kg\s*/\s*m\s*[?]",
     "kg/m2 superscript read as '?'"),
    (r"(?<![≥≤])=\s*\d",
     "bare '=' before a number — HIGH RISK: verify it is not a misread ≥ or ≤"),
]


# ---------------------------------------------------------------------------

def context_of(text: str, start: int, end: int, before: int = 70, after: int = 40) -> str:
    s = max(0, start - before)
    e = min(len(text), end + after)
    return " ".join(text[s:e].split())


def main():
    if not OCR_FILE.exists():
        print(f"[ERROR] {OCR_FILE} not found. Run extract_ssc2026.py first.")
        return

    text = OCR_FILE.read_text(encoding="utf-8", errors="replace")

    # split per page so every finding traces to an image
    parts = re.split(r"={70}\nPAGE (\d+)", text)

    lines = [
        "NUMBERS TO VERIFY AGAINST PAGE IMAGES",
        "=" * 72,
        "",
        "Work top to bottom. Section 1 first — it is where the confirmed",
        "errors were found.",
        "",
        "Confirmed OCR errors in this document (image vs OCR):",
        "    statement 66   image: SpO2 >= 96     OCR: '= 96'",
        "    statement 92   image: >=180 mg/dL    OCR: '=180'",
        "    statement 96   image: pH <=7.2       OCR: '<7.2'",
        "",
        "In all three the digits were right and the operator was wrong.",
        "Check operators before digits.",
        "",
        "=" * 72,
        "",
    ]

    # ---------- SECTION 1: comparison operators ----------
    lines += [
        "SECTION 1 — COMPARISON OPERATORS  (highest priority)",
        "=" * 72,
        "",
        "For each entry confirm the operator on the image is EXACTLY what OCR",
        "produced. >= <= > < = are not interchangeable.",
        "",
    ]

    op_count = 0
    noise_filtered = 0
    for i in range(1, len(parts), 2):
        page = parts[i]
        content = parts[i + 1] if i + 1 < len(parts) else ""

        found = []
        for m in re.finditer(COMPARISON_PATTERN, content):
            if SYMBOL_NOISE.match(m.group().strip()):
                noise_filtered += 1
                continue
            found.append(m)

        if not found:
            continue

        lines.append(f"--- PAGE {page}   (image: page_images/page_{int(page):02d}*.png) ---")
        lines.append("")
        for m in found:
            lines.append(f"  [ ] OCR read:  {m.group().strip()}")
            lines.append(f"      context:   ...{context_of(content, m.start(), m.end())}...")
            lines.append(f"      confirm operator on image:  >= ?  <= ?  > ?  < ?  = ?")
            lines.append("")
            op_count += 1

    if noise_filtered:
        lines.append(f"({noise_filtered} match(es) filtered as symbol-key graphics misread by OCR,")
        lines.append(" e.g. '(<3)' from the coloured circles — not clinical values.)")
        lines.append("")

    # ---------- SECTION 2: clinical values ----------
    lines += [
        "",
        "=" * 72,
        "SECTION 2 — CLINICAL VALUES",
        "=" * 72,
        "",
        "Category labels are hints from the unit, not identifications of the",
        "analyte. Example: '10 mmol/L' in statement 92 is glucose, not lactate.",
        "",
    ]

    val_count = 0
    for i in range(1, len(parts), 2):
        page = parts[i]
        content = parts[i + 1] if i + 1 < len(parts) else ""

        page_findings = []
        seen = set()

        for label, pattern in PATTERNS.items():
            for m in re.finditer(pattern, content, re.IGNORECASE):
                key = (m.start(), m.end())
                # a longer, more specific match wins over a shorter one
                if any(s <= m.start() and m.end() <= e for s, e in seen):
                    continue
                seen.add(key)
                page_findings.append((label, m.group().strip(),
                                      context_of(content, m.start(), m.end())))

        if page_findings:
            lines.append(f"--- PAGE {page}   (image: page_images/page_{int(page):02d}*.png) ---")
            lines.append("")
            for label, value, ctx in page_findings:
                lines.append(f"  [ ] {label}:  {value}")
                lines.append(f"      context: ...{ctx}...")
                lines.append("")
                val_count += 1

    # ---------- SECTION 3: corruption signatures ----------
    lines += [
        "",
        "=" * 72,
        "SECTION 3 — OCR CORRUPTION SIGNATURES",
        "=" * 72,
        "",
    ]

    corruption_total = 0
    for pattern, description in CORRUPTION_SIGNS:
        hits = list(re.finditer(pattern, text))
        if not hits:
            continue
        lines.append(f"  {description}  —  {len(hits)} occurrence(s)")
        for h in hits[:12]:
            lines.append(f"      '{h.group().strip()}'  in:  ...{context_of(text, h.start(), h.end(), 55, 30)}...")
        lines.append("")
        corruption_total += len(hits)

    if corruption_total == 0:
        lines.append("  No corruption signatures matched.")
        lines.append("")

    lines += [
        "",
        "=" * 72,
        "WHAT PATTERN MATCHING CANNOT CATCH",
        "=" * 72,
        "",
        "A clean '5' misread as a clean '6' produces no warning anywhere in",
        "this file. Neither does a dropped digit that still leaves a plausible",
        "number. Sections 1-3 narrow where to look; they do not replace",
        "reading the images.",
        "",
        "=" * 72,
        f"Comparison operators to confirm : {op_count}",
        f"Clinical values to confirm      : {val_count}",
        f"Corruption signatures flagged   : {corruption_total}",
        "=" * 72,
    ]

    out = OUTPUT_DIR / "NUMBERS_TO_VERIFY.txt"
    out.write_text("\n".join(lines), encoding="utf-8")

    print(f"[OK] Comparison operators : {op_count}")
    print(f"[OK] Clinical values      : {val_count}")
    print(f"[OK] Corruption flags     : {corruption_total}")
    print(f"\nWritten to: {out}")
    print("Start with SECTION 1.")


if __name__ == "__main__":
    main()
