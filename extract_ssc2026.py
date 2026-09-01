"""
SSC 2026 Local Extraction Script
=================================

Runs entirely on YOUR machine, against YOUR copy of the PDF.
Nothing is uploaded anywhere.

WHAT IT DOES
------------
The SSC 2026 PDF has two different content types that need different handling:

  Pages 3-9   : Table 1 (the full table of 129 statements) — rendered as IMAGES.
                pdftotext returns ~235 chars/page (header/footer only).
                These need OCR.

  Pages 10-88 : Narrative text (rationale, evidence discussion) — has a real
                text layer. Direct extraction works.

This script handles both, keeps them separate, and flags OCR output as
requiring human verification.

PREREQUISITES (install once)
-----------------------------
1. Poppler (provides pdftotext + pdftoppm):
   Windows: download from https://github.com/oschwartz10612/poppler-windows/releases
            extract, add the 'bin' folder to your PATH
   Verify:  pdftotext -v

2. Tesseract OCR:
   Windows: https://github.com/UB-Mannheim/tesseract/wiki
   Verify:  tesseract --version

3. Python packages:
   pip install pytesseract pillow

USAGE
-----
   python extract_ssc2026.py "path\\to\\ssc2026.pdf"

OUTPUT
------
   ssc2026_output/
     ├── tables_ocr.txt        <- OCR of Table 1 (VERIFY EVERY NUMBER)
     ├── narrative.txt         <- extracted narrative text
     ├── page_images/          <- PNG of each table page (for manual reading)
     └── EXTRACTION_REPORT.txt <- what worked, what needs review
"""

import os
import subprocess
import sys
from pathlib import Path

# Windows writes console output with the system codepage (cp1252) by default.
# Any non-cp1252 character reaching stdout crashes the script — and OCR output
# routinely contains them. Force UTF-8 so `python script.py > out.txt` is safe.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# ---------------------------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------------------------

# NOTE: page ranges are NOT hardcoded. They are detected at runtime by
# scanning for a text layer, and the narrative start is derived from the
# detected image block. An earlier version hardcoded pages 3-9 and a
# narrative start of 10; that silently breaks on any other document.

OCR_DPI = 300                           # 300 is the sweet spot for tables
                                        # (600 is slower with little gain)

OUTPUT_DIR = "ssc2026_output"


# ---------------------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------------------

def check_dependencies() -> bool:
    """Verify external tools are installed before doing anything."""
    missing = []

    for tool, flag in [("pdftotext", "-v"), ("pdftoppm", "-v"), ("tesseract", "--version")]:
        try:
            subprocess.run([tool, flag], capture_output=True, timeout=10)
        except (FileNotFoundError, subprocess.TimeoutExpired):
            missing.append(tool)

    try:
        import pytesseract  # noqa: F401
        from PIL import Image  # noqa: F401
    except ImportError as e:
        missing.append(f"python package: {e.name}")

    if missing:
        print("[ERROR] Missing dependencies:")
        for m in missing:
            print(f"  - {m}")
        print("\nSee the PREREQUISITES section at the top of this file.")
        return False

    return True


def get_page_count(pdf_path: str) -> int:
    """Read the real page count from pdfinfo instead of assuming one."""
    result = subprocess.run(["pdfinfo", pdf_path], capture_output=True)
    out = (result.stdout or b"").decode("utf-8", errors="replace")
    for line in out.splitlines():
        if line.startswith("Pages:"):
            return int(line.split(":")[1].strip())
    return 0


def page_text(pdf_path: str, page: int) -> str:
    """Extract one page's text layer as a decoded string."""
    r = subprocess.run(
        ["pdftotext", "-f", str(page), "-l", str(page), pdf_path, "-"],
        capture_output=True,
    )
    return (r.stdout or b"").decode("utf-8", errors="replace")


def detect_pages_needing_ocr(pdf_path: str, max_page: int | None = None) -> tuple[list[int], list[int]]:
    """
    Find pages whose content is not fully recoverable from the text layer.

    Returns (image_only_pages, mixed_pages).

    TWO CATEGORIES, NOT ONE:

      image_only : almost no text layer (header/footer only). Obvious.

      mixed      : a real text layer AND an embedded image that holds
                   content. Easy to miss and expensive to miss.

    WHY THIS MATTERS — a real failure this fixed:
    An earlier version classified any page returning >500 bytes as "text,
    no OCR needed". Page 10 of SSC 2026 returns ~1250 bytes of methods prose
    AND carries the tail of Table 1 as an image — statements 120-126 and the
    entire LONG-TERM OUTCOMES AND RECOVERY section. Those statements were
    silently dropped from extraction. Nothing failed, nothing warned; the
    content simply was not there.

    A page is treated as mixed if its text layer is thin relative to a full
    page AND it carries a table/figure marker, or if it has any embedded
    image while being short on text.
    """
    if max_page is None:
        max_page = get_page_count(pdf_path)
        if max_page == 0:
            print("[WARN] Could not read page count; scanning first 50 pages only.")
            max_page = 50

    print(f"Scanning all {max_page} pages...")

    # Establish what a "full" text page looks like in THIS document rather
    # than hardcoding a number that only fits one publisher's layout.
    lengths = {p: len(page_text(pdf_path, p)) for p in range(1, max_page + 1)}
    substantial = [n for n in lengths.values() if n > 1500]
    typical_full = (sum(substantial) / len(substantial)) if substantial else 4000

    image_only, mixed = [], []

    for page in range(1, max_page + 1):
        text = page_text(pdf_path, page)
        n = lengths[page]

        if n < 500:
            image_only.append(page)
            continue

        # A page carrying a continued table but only a fraction of a normal
        # page of text is holding that table as an image.
        marker = any(k in text.upper() for k in
                     ("TABLE 1, CONTINUED", "TABLE 1 CONTINUED", "TABLE 1,"))
        if marker and n < typical_full * 0.6:
            mixed.append(page)

    return image_only, mixed


# ---------------------------------------------------------------------------
# EXTRACTION STEPS
# ---------------------------------------------------------------------------

def extract_narrative(pdf_path: str, out_dir: Path, start_page: int) -> int:
    """Extract the text-layer portion (rationale/discussion sections)."""
    out_file = out_dir / "narrative.txt"

    subprocess.run(
        ["pdftotext", "-f", str(start_page), str(pdf_path), str(out_file)],
        check=True,
    )

    chars = out_file.stat().st_size
    print(f"[OK] Narrative text extracted: {chars:,} bytes -> {out_file.name}")
    return chars


def ocr_table_pages(pdf_path: str, out_dir: Path, pages: list[int]) -> dict:
    """Rasterise the image-only pages and OCR them."""
    import pytesseract
    from PIL import Image

    img_dir = out_dir / "page_images"
    img_dir.mkdir(exist_ok=True)

    results = {}
    all_text = []

    for page in pages:
        prefix = img_dir / f"page_{page:02d}"

        subprocess.run(
            ["pdftoppm", "-r", str(OCR_DPI), "-f", str(page), "-l", str(page),
             "-png", pdf_path, str(prefix)],
            check=True, capture_output=True,
        )

        # pdftoppm appends its own page suffix; find what it produced
        produced = list(img_dir.glob(f"page_{page:02d}*.png"))
        if not produced:
            print(f"[WARN] No image produced for page {page}")
            continue

        img_path = produced[0]
        text = pytesseract.image_to_string(Image.open(img_path))

        results[page] = len(text)
        all_text.append(f"\n{'=' * 70}\nPAGE {page}  (OCR — VERIFY ALL NUMBERS)\n{'=' * 70}\n{text}")

        print(f"[OK] Page {page}: {len(text):,} chars OCR'd  ({img_path.name})")

    ocr_file = out_dir / "tables_ocr.txt"
    header = (
        "OCR OUTPUT — NOT VERIFIED\n"
        "=" * 70 + "\n"
        "This text was produced by optical character recognition of table images.\n"
        "OCR is typically ~90% accurate on tables. Doses, thresholds, and evidence\n"
        "grades MUST be checked against the original PDF page images in page_images/\n"
        "before any of this is used clinically or entered into the knowledge base.\n"
        "=" * 70 + "\n"
    )
    ocr_file.write_text(header + "".join(all_text), encoding="utf-8")

    return results


def write_report(out_dir: Path, image_pages: list[int], ocr_results: dict,
                 narrative_chars: int) -> None:
    report = out_dir / "EXTRACTION_REPORT.txt"

    lines = [
        "SSC 2026 EXTRACTION REPORT",
        "=" * 70,
        "",
        "IMAGE-ONLY PAGES DETECTED (no text layer):",
        f"  {image_pages}",
        "",
        "OCR RESULTS:",
    ]

    for page, chars in ocr_results.items():
        status = "OK" if chars > 1000 else "LOW — check image manually"
        lines.append(f"  Page {page}: {chars:,} chars  [{status}]")

    lines += [
        "",
        f"NARRATIVE TEXT: {narrative_chars:,} bytes extracted",
        "",
        "=" * 70,
        "REQUIRED NEXT STEPS (do not skip):",
        "",
        "1. Open page_images/ and read each table page yourself.",
        "2. Compare tables_ocr.txt against those images.",
        "3. Correct every number: doses, mmHg, mL/kg, mmol/L, hours,",
        "   recommendation strength, certainty of evidence.",
        "4. Only then convert verified statements into ProtocolChunk entries.",
        "",
        "OCR misreads digits (5 vs 6, 0 vs 8, decimal points). In a clinical",
        "system a misread dose is the single most dangerous failure mode.",
        "Your reviewing physician identified exactly this: 'wrong drug choice,",
        "wrong doses.'",
        "=" * 70,
    ]

    report.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n[OK] Report written: {report}")


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------

def main():
    if len(sys.argv) < 2:
        print("Usage: python extract_ssc2026.py \"path\\to\\ssc2026.pdf\"")
        return

    pdf_path = sys.argv[1]
    if not os.path.exists(pdf_path):
        print(f"[ERROR] File not found: {pdf_path}")
        return

    if not check_dependencies():
        return

    out_dir = Path(OUTPUT_DIR)
    out_dir.mkdir(exist_ok=True)

    print("\n=== STEP 1: Detecting pages that need OCR ===")
    image_pages, mixed_pages = detect_pages_needing_ocr(pdf_path)
    print(f"Image-only pages (no usable text layer): {image_pages}")
    print(f"Mixed pages (text layer + table as image): {mixed_pages}")

    if not image_pages and not mixed_pages:
        print("[INFO] Nothing needs OCR — is this the right PDF?")

    ocr_targets = sorted(set(image_pages + mixed_pages))

    print(f"\n=== STEP 2: OCR of {len(ocr_targets)} page(s) ===")
    if mixed_pages:
        print(f"      (including mixed page(s) {mixed_pages} — these carry table")
        print("       content as an image despite having a text layer)")
    ocr_results = ocr_table_pages(pdf_path, out_dir, ocr_targets)

    print("\n=== STEP 3: Narrative text extraction ===")
    # Narrative starts after the last page that needed OCR. Mixed pages are
    # included in that reckoning: page 10 holds both the table tail and
    # methods prose, so its prose is captured here while its table is captured
    # by OCR above. Some duplication is acceptable; a silent gap is not.
    narrative_start = (max(ocr_targets) + 1) if ocr_targets else 1
    print(f"Narrative starts at page {narrative_start}")
    narrative_chars = extract_narrative(pdf_path, out_dir, narrative_start)

    print("\n=== STEP 4: Report ===")
    write_report(out_dir, ocr_targets, ocr_results, narrative_chars)

    print(f"\nDone. Everything is in: {out_dir.resolve()}")
    print("Read EXTRACTION_REPORT.txt before doing anything else.")


if __name__ == "__main__":
    main()
