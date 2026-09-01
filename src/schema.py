"""
Schema for clinical protocol chunks.

CRITICAL RULE: Every chunk MUST carry enough metadata to:
1. Trace back to its exact source (for the doctor to verify)
2. Filter by patient population (adult vs pediatric vs neonatal)
3. Distinguish reviewed/validated content from unreviewed placeholder content
4. Flag whether it contains a numeric dose/threshold (needs hybrid retrieval)
5. Distinguish WHERE a tool/protocol is validated for use (ward vs ICU)
6. Explicitly record known evidence gaps instead of silently omitting them

CHANGELOG:
- v2: Added `applicable_setting` and `evidence_gap_note` fields following
  review feedback from Dr. Abdulrahman Al-Faris, who correctly noted that
  qSOFA-based screening (SCREEN trial, JAMA 2025) is validated for WARD
  patients (outside ICU), and that daily SOFA is validated INSIDE the ICU
  for severity documentation but NOT established as an early-detection tool.
  Without these fields, the system could present a tool outside its
  validated context — a patient-safety issue, not a cosmetic one.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class ChunkType(str, Enum):
    ALGORITHM_STEP = "algorithm_step"
    DOSING_TABLE = "dosing_table"
    DIAGNOSTIC_CRITERION = "diagnostic_criterion"
    SCREENING_TOOL = "screening_tool"          # NEW: qSOFA, SOFA, NEWS etc.
    BACKGROUND = "background"
    MONITORING_PARAMETER = "monitoring_parameter"


class ReviewStatus(str, Enum):
    UNREVIEWED_PLACEHOLDER = "unreviewed_placeholder"
    # Content extracted from the source document and cross-checked against the
    # page images for OCR errors, but NOT yet reviewed by a physician.
    # This is stronger than a placeholder and weaker than clinical sign-off.
    EXTRACTION_VERIFIED = "extraction_verified"
    PHYSICIAN_REVIEWED = "physician_reviewed"
    NEEDS_UPDATE = "needs_update"


class RecommendationStrength(str, Enum):
    """
    SSC 2026 grading. A physician asking "is this strong or conditional?"
    is asking a different question from "what does the guideline say" —
    both must be answerable.
    """
    STRONG_FOR = "strong_recommendation_for"
    CONDITIONAL_FOR = "conditional_recommendation_for"
    CONDITIONAL_AGAINST = "conditional_recommendation_against"
    STRONG_AGAINST = "strong_recommendation_against"
    GOOD_PRACTICE_STATEMENT = "good_practice_statement"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"
    NOT_APPLICABLE = "not_applicable"


class CertaintyOfEvidence(str, Enum):
    """GRADE certainty. Good practice statements are not graded."""
    HIGH = "high"
    MODERATE = "moderate"
    LOW = "low"
    VERY_LOW = "very_low"
    NOT_GRADED = "not_graded"


class ApplicableSetting(str, Enum):
    """
    WHERE this content is validated for use. Critical distinction raised by
    Dr. Abdulrahman Al-Faris: a tool validated for ward patients is NOT
    automatically valid inside the ICU, and vice versa.
    """
    WARD_PRE_ICU = "ward_pre_icu"        # general ward / before ICU admission
    INSIDE_ICU = "inside_icu"            # validated for use within the ICU
    EMERGENCY_DEPT = "emergency_dept"
    PREHOSPITAL = "prehospital"
    ANY_SETTING = "any_setting"          # use sparingly — most things are setting-specific


@dataclass
class ProtocolChunk:
    # Identity
    chunk_id: str
    content: str

    # Clinical classification
    condition: str
    unit: str
    age_group: str                       # "adult" | "pediatric" | "neonatal"
    chunk_type: ChunkType
    applicable_setting: ApplicableSetting  # NEW in v2 — mandatory, no default

    # Source traceability (mandatory)
    source_name: str
    source_url: str
    source_section: Optional[str] = None

    # Governance / safety
    review_status: ReviewStatus = ReviewStatus.UNREVIEWED_PLACEHOLDER
    reviewing_physician: Optional[str] = None
    last_reviewed_date: Optional[str] = None

    # SSC 2026 structure. statement_number is the anchor for verification:
    # a physician can open the guideline and go straight to that statement.
    statement_number: Optional[int] = None
    recommendation_strength: RecommendationStrength = RecommendationStrength.NOT_APPLICABLE
    certainty_of_evidence: CertaintyOfEvidence = CertaintyOfEvidence.NOT_GRADED

    # Records any OCR correction applied to this chunk, so the correction is
    # auditable rather than silently baked in.
    ocr_correction_note: Optional[str] = None

    # NEW in v2: explicit documentation of known limitations / evidence gaps.
    # If a tool is validated for one purpose but NOT another, say so here.
    evidence_gap_note: Optional[str] = None

    # Retrieval hints
    contains_dose_or_threshold: bool = False
    keywords: list[str] = field(default_factory=list)

    def to_metadata_dict(self) -> dict:
        """Flat dict for ChromaDB metadata (Chroma does not accept nested objects)."""
        return {
            "chunk_id": self.chunk_id,
            "condition": self.condition,
            "unit": self.unit,
            "age_group": self.age_group,
            "chunk_type": self.chunk_type.value,
            "applicable_setting": self.applicable_setting.value,
            "source_name": self.source_name,
            "source_url": self.source_url,
            "source_section": self.source_section or "",
            "review_status": self.review_status.value,
            "reviewing_physician": self.reviewing_physician or "",
            "last_reviewed_date": self.last_reviewed_date or "",
            "statement_number": self.statement_number or 0,
            "recommendation_strength": self.recommendation_strength.value,
            "certainty_of_evidence": self.certainty_of_evidence.value,
            "ocr_correction_note": self.ocr_correction_note or "",
            "evidence_gap_note": self.evidence_gap_note or "",
            "contains_dose_or_threshold": self.contains_dose_or_threshold,
            "keywords": ",".join(self.keywords),
        }
