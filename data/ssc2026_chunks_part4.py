"""
SSC 2026 — Clinical Protocol Chunks, part 4
============================================

Adjunctive therapies, plus three domains that were entirely absent from the
knowledge base until now:

    GOALS OF CARE                    statements 100-107
    TRANSITIONS OF CARE              statements 108-123
    LONG-TERM OUTCOMES AND RECOVERY  statements 124-129

Statements 120-129 were missed by the original extraction. Page 10 of the PDF
carries the tail of Table 1 as an image while also having a text layer of
methods prose; the script classified it as "text, no OCR needed" and skipped
it without warning. See ssc2026_chunks_part2.py header and
detect_pages_needing_ocr() in extract_ssc2026.py.

A physician asking about discharge planning, palliative care integration, or
post-sepsis follow-up got nothing before this file existed.

All chunks are EXTRACTION_VERIFIED, not clinically reviewed.
"""

from src.schema import (
    ProtocolChunk,
    ChunkType,
    ReviewStatus,
    ApplicableSetting,
    RecommendationStrength,
    CertaintyOfEvidence,
)

SSC = "Surviving Sepsis Campaign 2026 (ESICM/SCCM joint guidelines)"
SSC_URL = (
    "https://sccm.org/survivingsepsiscampaign/guidelines-and-resources/"
    "surviving-sepsis-campaign-adult-guidelines"
)
V = ReviewStatus.EXTRACTION_VERIFIED
RS = RecommendationStrength
CE = CertaintyOfEvidence


def _c(**kw) -> ProtocolChunk:
    kw.setdefault("unit", "ICU")
    kw.setdefault("age_group", "adult")
    kw.setdefault("source_name", SSC)
    kw.setdefault("source_url", SSC_URL)
    kw.setdefault("review_status", V)
    return ProtocolChunk(**kw)


CHUNKS_PART4 = [

    # =====================================================================
    # ADDITIONAL AND ADJUNCTIVE THERAPIES (remaining)
    # =====================================================================

    _c(
        chunk_id="ssc2026_s080_antipyretics",
        content=(
            "For adults with sepsis or septic shock and fever, antipyretic therapy — "
            "either pharmacologic or surface cooling — is suggested AGAINST for the "
            "purpose of improving clinical outcomes. This does not apply to using "
            "these interventions for pain control or patient symptom control, or to "
            "patients with other indications for temperature control such as "
            "neurocritical care patients or patients after cardiac arrest."
        ),
        condition="sepsis",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Additional and Adjunctive Therapies — statement 80 (with Remark)",
        statement_number=80,
        recommendation_strength=RS.CONDITIONAL_AGAINST,
        certainty_of_evidence=CE.VERY_LOW,
        evidence_gap_note=(
            "SCOPE: against antipyretics for IMPROVING OUTCOMES. It does NOT "
            "prohibit them for comfort, pain, or symptom control, nor in "
            "neurocritical care or post-cardiac-arrest patients who have separate "
            "indications for temperature management."
        ),
        keywords=["antipyretic", "fever", "surface cooling", "paracetamol",
                  "temperature control", "against"],
    ),

    _c(
        chunk_id="ssc2026_s081_vitamin_c",
        content=(
            "For adults with sepsis or septic shock, using intravenous vitamin C is "
            "suggested against."
        ),
        condition="sepsis",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Additional and Adjunctive Therapies — statement 81",
        statement_number=81,
        recommendation_strength=RS.CONDITIONAL_AGAINST,
        certainty_of_evidence=CE.LOW,
        keywords=["vitamin C", "ascorbic acid", "IV vitamin C", "against"],
    ),

    _c(
        chunk_id="ssc2026_s082_ivig",
        content=(
            "For adults with sepsis or septic shock, using intravenous "
            "immunoglobulins is suggested against."
        ),
        condition="sepsis",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Additional and Adjunctive Therapies — statement 82",
        statement_number=82,
        recommendation_strength=RS.CONDITIONAL_AGAINST,
        certainty_of_evidence=CE.LOW,
        keywords=["IVIG", "immunoglobulin", "against", "immunotherapy"],
    ),

    _c(
        chunk_id="ssc2026_s083_blood_purification",
        content=(
            "For adults with sepsis or septic shock, blood purification therapies — "
            "including haemoperfusion, high-dose haemofiltration, and plasma exchange "
            "— are suggested AGAINST."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Additional and Adjunctive Therapies — statement 83",
        statement_number=83,
        recommendation_strength=RS.CONDITIONAL_AGAINST,
        certainty_of_evidence=CE.VERY_LOW,
        evidence_gap_note=(
            "BROADER THAN 2021. The 2021 statement addressed polymyxin B "
            "haemoperfusion specifically; the 2026 statement covers blood "
            "purification therapies generally — haemoperfusion, high-dose "
            "haemofiltration, and plasma exchange."
        ),
        keywords=["blood purification", "haemoperfusion", "hemoperfusion",
                  "plasma exchange", "haemofiltration", "cytokine adsorption",
                  "against"],
    ),

    _c(
        chunk_id="ssc2026_s084_polymyxin_b",
        content=(
            "For adults with sepsis or septic shock, using polymyxin B haemoperfusion "
            "is suggested against."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Additional and Adjunctive Therapies — statement 84",
        statement_number=84,
        recommendation_strength=RS.CONDITIONAL_AGAINST,
        certainty_of_evidence=CE.LOW,
        keywords=["polymyxin B", "haemoperfusion", "endotoxin removal", "against"],
    ),

    _c(
        chunk_id="ssc2026_s085_vitamin_d",
        content=(
            "For adults with sepsis or septic shock, using vitamin D therapy for "
            "sepsis treatment is suggested against. This does not pertain to patients "
            "who are on lower doses of vitamin D supplementation for other indications "
            "or receiving it as part of standard nutritional practice."
        ),
        condition="sepsis",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Additional and Adjunctive Therapies — statement 85 (with Remark)",
        statement_number=85,
        recommendation_strength=RS.CONDITIONAL_AGAINST,
        certainty_of_evidence=CE.VERY_LOW,
        evidence_gap_note=(
            "AGAINST vitamin D AS A SEPSIS TREATMENT. Routine supplementation for "
            "other indications, or as part of standard nutrition, is explicitly "
            "outside this statement."
        ),
        keywords=["vitamin D", "cholecalciferol", "supplementation", "against",
                  "sepsis treatment"],
    ),

    _c(
        chunk_id="ssc2026_s086_xuebijing",
        content=(
            "For adults with sepsis or septic shock, using XueBiJing injection outside "
            "of jurisdictions where it has regulatory approval is suggested against."
        ),
        condition="sepsis",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Additional and Adjunctive Therapies — statement 86",
        statement_number=86,
        recommendation_strength=RS.CONDITIONAL_AGAINST,
        certainty_of_evidence=CE.VERY_LOW,
        evidence_gap_note=(
            "The recommendation is jurisdiction-dependent: against use OUTSIDE "
            "jurisdictions where XueBiJing has regulatory approval. It does not "
            "make a recommendation for use where it is approved."
        ),
        keywords=["XueBiJing", "traditional Chinese medicine", "regulatory approval",
                  "jurisdiction"],
    ),

    _c(
        chunk_id="ssc2026_s088_probiotics",
        content=(
            "For adults with sepsis or septic shock, using probiotics is suggested "
            "against."
        ),
        condition="sepsis",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Additional and Adjunctive Therapies — statement 88",
        statement_number=88,
        recommendation_strength=RS.CONDITIONAL_AGAINST,
        certainty_of_evidence=CE.LOW,
        keywords=["probiotics", "against", "gut flora", "microbiome"],
    ),

    _c(
        chunk_id="ssc2026_s089_active_fluid_removal",
        content=(
            "For adults with septic shock AFTER the acute resuscitation phase, active "
            "fluid removal is suggested. Acute resuscitation refers to escalating "
            "doses of vasopressors, ongoing high doses of vasopressors, or needing "
            "ongoing volume expansion. Active fluid removal refers to diuretics and, "
            "if diuretics are insufficient, ultrafiltration or extracorporeal fluid "
            "removal. Factors to consider when deciding to initiate it include "
            "cardiorespiratory function, clinical course, vasopressor dose, peripheral "
            "oedema, weight, and fluid balance."
        ),
        condition="septic_shock",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Additional and Adjunctive Therapies — statement 89 (with Remark)",
        statement_number=89,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.VERY_LOW,
        evidence_gap_note=(
            "TIMING IS THE CONDITION: this applies AFTER the acute resuscitation "
            "phase, defined in the source as escalating or ongoing high-dose "
            "vasopressors or ongoing need for volume expansion. Applying it during "
            "active resuscitation inverts the intent."
        ),
        keywords=["fluid removal", "diuretics", "ultrafiltration", "de-resuscitation",
                  "fluid balance", "after resuscitation", "negative balance"],
    ),

    _c(
        chunk_id="ssc2026_s093_rrt_no_indication",
        content=(
            "For adults with sepsis or septic shock and acute kidney injury with NO "
            "definitive indication for renal replacement therapy, using renal "
            "replacement therapy is suggested against."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Additional and Adjunctive Therapies — statement 93",
        statement_number=93,
        recommendation_strength=RS.CONDITIONAL_AGAINST,
        certainty_of_evidence=CE.MODERATE,
        evidence_gap_note=(
            "AGAINST early or pre-emptive RRT when there is no definitive "
            "indication. Statement 94 covers modality choice once RRT IS indicated."
        ),
        keywords=["RRT", "renal replacement therapy", "acute kidney injury", "AKI",
                  "no indication", "early dialysis", "against"],
    ),

    _c(
        chunk_id="ssc2026_s094_rrt_modality",
        content=(
            "For adults with sepsis or septic shock and acute kidney injury WARRANTING "
            "renal replacement therapy, either continuous or intermittent renal "
            "replacement therapy is suggested."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Additional and Adjunctive Therapies — statement 94",
        statement_number=94,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.LOW,
        keywords=["CRRT", "intermittent haemodialysis", "RRT modality", "continuous",
                  "renal replacement"],
    ),

    _c(
        chunk_id="ssc2026_s095_bicarbonate_lactic_acidaemia",
        content=(
            "For adults with septic shock and hypoperfusion-induced lactic acidaemia, "
            "using sodium bicarbonate therapy to improve haemodynamics or to reduce "
            "vasopressor requirements is suggested AGAINST."
        ),
        condition="septic_shock",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Additional and Adjunctive Therapies — statement 95",
        statement_number=95,
        recommendation_strength=RS.CONDITIONAL_AGAINST,
        certainty_of_evidence=CE.LOW,
        evidence_gap_note=(
            "AGAINST bicarbonate for lactic acidaemia to improve haemodynamics or "
            "spare vasopressors. Statement 96 is FOR bicarbonate in a different "
            "situation: severe metabolic acidaemia with pH <= 7.2 AND AKIN 2 or 3. "
            "The two statements must never be merged — the indication decides."
        ),
        keywords=["sodium bicarbonate", "lactic acidaemia", "hypoperfusion",
                  "against", "haemodynamics", "vasopressor requirement"],
    ),

    _c(
        chunk_id="ssc2026_s099_vte_pharmacologic_alone",
        content=(
            "For adults with sepsis or septic shock, pharmacological VTE prophylaxis "
            "alone is suggested over pharmacological VTE prophylaxis plus mechanical "
            "VTE prophylaxis."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Additional and Adjunctive Therapies — statement 99",
        statement_number=99,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.MODERATE,
        keywords=["VTE prophylaxis", "mechanical prophylaxis", "compression devices",
                  "pharmacological alone"],
    ),

    # =====================================================================
    # GOALS OF CARE  (statements 100-107) — entirely absent before this
    # =====================================================================

    _c(
        chunk_id="ssc2026_s100_discuss_goals",
        content=(
            "For adults with sepsis or septic shock, clinicians should discuss goals "
            "of care and prognosis with patients and/or families."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Goals of Care — statement 100",
        statement_number=100,
        recommendation_strength=RS.GOOD_PRACTICE_STATEMENT,
        certainty_of_evidence=CE.NOT_GRADED,
        keywords=["goals of care", "prognosis", "family discussion", "communication",
                  "shared decision making"],
    ),

    _c(
        chunk_id="ssc2026_s101_goals_timing",
        content=(
            "For adults with sepsis or septic shock, addressing goals of care early — "
            "within 72 hours — is suggested over late (72 hours or later)."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Goals of Care — statement 101",
        statement_number=101,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.LOW,
        contains_dose_or_threshold=True,
        keywords=["goals of care", "72 hours", "early", "timing", "family meeting"],
    ),

    _c(
        chunk_id="ssc2026_s102_goals_criteria",
        content=(
            "For adults with sepsis or septic shock, there is insufficient evidence to "
            "issue a recommendation regarding the use of a specific standardised "
            "criterion to identify patients for goals of care discussions."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Goals of Care — statement 102",
        statement_number=102,
        recommendation_strength=RS.INSUFFICIENT_EVIDENCE,
        certainty_of_evidence=CE.NOT_GRADED,
        evidence_gap_note=(
            "No validated trigger criterion is recommended for identifying which "
            "patients need a goals of care discussion. Statement 100 still requires "
            "the discussion; it just does not specify how to select patients."
        ),
        keywords=["goals of care", "trigger criteria", "standardised criterion",
                  "patient selection", "insufficient evidence"],
    ),

    _c(
        chunk_id="ssc2026_s103_advance_directives",
        content=(
            "Health systems should implement strategies to ensure that patients being "
            "discharged from hospital after sepsis or septic shock have the "
            "opportunity to execute advance directives."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Goals of Care — statement 103",
        statement_number=103,
        recommendation_strength=RS.GOOD_PRACTICE_STATEMENT,
        certainty_of_evidence=CE.NOT_GRADED,
        keywords=["advance directives", "discharge", "health system", "advance care "
                  "planning"],
    ),

    _c(
        chunk_id="ssc2026_s104_advance_care_predischarge",
        content=(
            "For adults with sepsis or septic shock, there is insufficient evidence to "
            "issue a recommendation on the systematic establishment of advance care "
            "directives prior to hospital discharge."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Goals of Care — statement 104",
        statement_number=104,
        recommendation_strength=RS.INSUFFICIENT_EVIDENCE,
        certainty_of_evidence=CE.NOT_GRADED,
        evidence_gap_note=(
            "Read with statement 103, which is a good practice statement that "
            "systems should ensure the OPPORTUNITY to execute advance directives. "
            "What lacks evidence is SYSTEMATIC establishment of them before "
            "discharge."
        ),
        keywords=["advance care directives", "systematic", "pre-discharge",
                  "insufficient evidence"],
    ),

    _c(
        chunk_id="ssc2026_s105_time_limited_trials",
        content=(
            "For adults with sepsis or septic shock, there is insufficient evidence to "
            "issue a recommendation regarding formal time-limited trials of critical "
            "care. A time-limited trial is a collaborative plan to use life-sustaining "
            "therapy for a defined duration, after which the response to therapy "
            "informs the decision whether to continue or escalate curative-intent ICU "
            "care, or to instead focus on care with other goals."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Goals of Care — statement 105 (with Remark)",
        statement_number=105,
        recommendation_strength=RS.INSUFFICIENT_EVIDENCE,
        certainty_of_evidence=CE.NOT_GRADED,
        keywords=["time-limited trial", "TLT", "life-sustaining therapy",
                  "escalation of care", "withdrawal", "insufficient evidence"],
    ),

    _c(
        chunk_id="ssc2026_s106_palliative_principles",
        content=(
            "The principles of palliative care — which may include palliative care "
            "consultation based on clinician judgement — should be integrated into the "
            "treatment plan, when appropriate, to address patient and family symptoms "
            "and suffering."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Goals of Care — statement 106",
        statement_number=106,
        recommendation_strength=RS.GOOD_PRACTICE_STATEMENT,
        certainty_of_evidence=CE.NOT_GRADED,
        keywords=["palliative care", "symptoms", "suffering", "treatment plan",
                  "comfort"],
    ),

    _c(
        chunk_id="ssc2026_s107_routine_palliative_consult",
        content=(
            "For adults with sepsis or septic shock, routine formal palliative care "
            "consultation for ALL patients is suggested AGAINST, in favour of "
            "palliative care consultation based on clinician judgement."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Goals of Care — statement 107",
        statement_number=107,
        recommendation_strength=RS.CONDITIONAL_AGAINST,
        certainty_of_evidence=CE.MODERATE,
        evidence_gap_note=(
            "AGAINST ROUTINE consultation for all patients — NOT against palliative "
            "care. Statement 106 requires palliative principles be integrated into "
            "the treatment plan. The distinction is universal referral versus "
            "clinician-directed referral."
        ),
        keywords=["palliative care consultation", "routine", "clinician judgement",
                  "against", "referral"],
    ),

    # =====================================================================
    # TRANSITIONS OF CARE  (statements 108-123) — entirely absent before
    # =====================================================================

    _c(
        chunk_id="ssc2026_s108_transition_program",
        content=(
            "For adults with sepsis and septic shock admitted to ICU, using a critical "
            "care transition program is suggested, compared with usual care, upon "
            "transfer to the floor."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Transitions of Care — statement 108",
        statement_number=108,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.VERY_LOW,
        keywords=["transition program", "ICU discharge", "transfer to floor",
                  "step-down", "handover"],
    ),

    _c(
        chunk_id="ssc2026_s109_handoff_process",
        content=(
            "For adults with sepsis or septic shock, using a handoff process for "
            "critically important information at transitions of care is suggested over "
            "no such handoff process."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Transitions of Care — statement 109",
        statement_number=109,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.VERY_LOW,
        keywords=["handoff", "handover", "transitions of care", "communication",
                  "information transfer"],
    ),

    _c(
        chunk_id="ssc2026_s110_social_needs_screening",
        content=(
            "Hospitals and health systems should screen patients with sepsis or septic "
            "shock for economic and social support needs — including housing, "
            "nutritional, financial, and spiritual support — and make referrals where "
            "available to meet these needs."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Transitions of Care — statement 110",
        statement_number=110,
        recommendation_strength=RS.GOOD_PRACTICE_STATEMENT,
        certainty_of_evidence=CE.NOT_GRADED,
        keywords=["social needs", "housing", "financial", "spiritual support",
                  "referral", "social determinants"],
    ),

    _c(
        chunk_id="ssc2026_s111_medication_reconciliation",
        content=(
            "For adults with sepsis or septic shock, comprehensive medication "
            "reconciliation should be performed at transitions in care, including at "
            "ICU and hospital discharge."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Transitions of Care — statement 111",
        statement_number=111,
        recommendation_strength=RS.GOOD_PRACTICE_STATEMENT,
        certainty_of_evidence=CE.NOT_GRADED,
        keywords=["medication reconciliation", "ICU discharge", "hospital discharge",
                  "transitions"],
    ),

    _c(
        chunk_id="ssc2026_s112_pharmacist_reconciliation",
        content=(
            "For adults with sepsis or septic shock, comprehensive medication "
            "reconciliation using a pharmacist-based approach at transitions in care "
            "is suggested."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Transitions of Care — statement 112",
        statement_number=112,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.VERY_LOW,
        keywords=["pharmacist", "medication reconciliation", "transitions",
                  "multidisciplinary"],
    ),

    _c(
        chunk_id="ssc2026_s113_shared_discharge_planning",
        content=(
            "Clinical teams should provide adults with sepsis or septic shock and "
            "their families the opportunity to participate in shared decision making "
            "in post-ICU and hospital discharge planning, to ensure discharge plans are "
            "acceptable and feasible."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Transitions of Care — statement 113",
        statement_number=113,
        recommendation_strength=RS.GOOD_PRACTICE_STATEMENT,
        certainty_of_evidence=CE.NOT_GRADED,
        keywords=["shared decision making", "discharge planning", "family",
                  "post-ICU", "feasible"],
    ),

    _c(
        chunk_id="ssc2026_s114_discharge_information",
        content=(
            "For adult survivors of sepsis or septic shock and their families, "
            "clinicians should provide information about the hospital stay, sepsis and "
            "related diagnoses, treatments, and common impairments after sepsis, in "
            "both the written and verbal discharge summary."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Transitions of Care — statement 114",
        statement_number=114,
        recommendation_strength=RS.GOOD_PRACTICE_STATEMENT,
        certainty_of_evidence=CE.NOT_GRADED,
        keywords=["discharge summary", "patient information", "impairments",
                  "survivors", "education"],
    ),

    _c(
        chunk_id="ssc2026_s115_followup_new_impairments",
        content=(
            "For adults with sepsis or septic shock who developed new impairments, "
            "hospital discharge plans should include follow-up with clinicians able to "
            "support and manage new and long-term sequelae."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Transitions of Care — statement 115",
        statement_number=115,
        recommendation_strength=RS.GOOD_PRACTICE_STATEMENT,
        certainty_of_evidence=CE.NOT_GRADED,
        keywords=["follow-up", "new impairments", "long-term sequelae",
                  "discharge planning", "post-sepsis"],
    ),

    _c(
        chunk_id="ssc2026_s116_transition_information",
        content=(
            "Healthcare systems should implement strategies to ensure that patients, "
            "their families, and their primary care providers are provided with "
            "adequate information to navigate the transition out of hospital."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Transitions of Care — statement 116",
        statement_number=116,
        recommendation_strength=RS.GOOD_PRACTICE_STATEMENT,
        certainty_of_evidence=CE.NOT_GRADED,
        keywords=["primary care", "transition out of hospital", "information",
                  "health system", "continuity"],
    ),

    _c(
        chunk_id="ssc2026_s117_discharge_planning_process",
        content=(
            "For adults who survive hospitalisation with sepsis or septic shock, there "
            "is insufficient evidence to issue a recommendation regarding a specific "
            "structured multi-component discharge planning process."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Transitions of Care — statement 117",
        statement_number=117,
        recommendation_strength=RS.INSUFFICIENT_EVIDENCE,
        certainty_of_evidence=CE.NOT_GRADED,
        keywords=["discharge planning", "structured process", "multi-component",
                  "insufficient evidence"],
    ),

    _c(
        chunk_id="ssc2026_s118_discharge_information_duplicate",
        content=(
            "For adult survivors of sepsis or septic shock and their families, "
            "clinicians should provide information about the hospital stay, sepsis and "
            "related diagnoses, treatments, and common impairments after sepsis, in "
            "both the written and verbal discharge summary."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Transitions of Care — statement 118",
        statement_number=118,
        recommendation_strength=RS.GOOD_PRACTICE_STATEMENT,
        certainty_of_evidence=CE.NOT_GRADED,
        evidence_gap_note=(
            "TEXTUALLY IDENTICAL TO STATEMENT 114 in the published table — both "
            "appear in Transitions of Care with the same wording. Recorded here "
            "rather than omitted, so that the numbering matches the source and a "
            "physician looking up statement 118 finds it. If a future erratum "
            "clarifies the intended difference, this chunk should be revised."
        ),
        keywords=["discharge summary", "patient information", "impairments",
                  "survivors", "education", "duplicate of 114"],
    ),

    _c(
        chunk_id="ssc2026_s119_sepsis_education",
        content=(
            "For adults with sepsis and septic shock and their families, offering "
            "written and verbal sepsis education — covering diagnosis, treatment, and "
            "post-ICU/sepsis syndrome — is suggested, both prior to hospital discharge "
            "and in the follow-up setting."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Transitions of Care — statement 119",
        statement_number=119,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.VERY_LOW,
        keywords=["patient education", "post-ICU syndrome", "post-sepsis syndrome",
                  "written information", "follow-up"],
    ),

    _c(
        chunk_id="ssc2026_s120_clinician_competency",
        content=(
            "Health systems should implement strategies to ensure clinicians have the "
            "knowledge and competency to support sepsis survivors and their families "
            "during the post-hospital recovery."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Transitions of Care — statement 120",
        statement_number=120,
        recommendation_strength=RS.GOOD_PRACTICE_STATEMENT,
        certainty_of_evidence=CE.NOT_GRADED,
        keywords=["clinician competency", "survivor support", "post-hospital",
                  "recovery", "training"],
    ),

    _c(
        chunk_id="ssc2026_s121_primary_care_education",
        content=(
            "There is insufficient evidence to issue a recommendation regarding "
            "providing sepsis-focused educational material to primary care providers "
            "as compared to usual care."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Transitions of Care — statement 121",
        statement_number=121,
        recommendation_strength=RS.INSUFFICIENT_EVIDENCE,
        certainty_of_evidence=CE.NOT_GRADED,
        keywords=["primary care education", "educational material", "GP",
                  "insufficient evidence"],
    ),

    _c(
        chunk_id="ssc2026_s122_survivor_support_strategies",
        content=(
            "Health systems should implement strategies to support sepsis survivors "
            "and their families during the post-hospital recovery."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Transitions of Care — statement 122",
        statement_number=122,
        recommendation_strength=RS.GOOD_PRACTICE_STATEMENT,
        certainty_of_evidence=CE.NOT_GRADED,
        keywords=["survivor support", "families", "post-hospital recovery",
                  "health system strategies"],
    ),

    _c(
        chunk_id="ssc2026_s123_early_followup",
        content=(
            "There is insufficient evidence to make a recommendation on early "
            "post-hospital discharge follow-up versus routine post-hospital discharge "
            "follow-up."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Transitions of Care — statement 123",
        statement_number=123,
        recommendation_strength=RS.INSUFFICIENT_EVIDENCE,
        certainty_of_evidence=CE.NOT_GRADED,
        keywords=["early follow-up", "post-discharge", "routine follow-up",
                  "timing", "insufficient evidence"],
    ),

    # =====================================================================
    # LONG-TERM OUTCOMES AND RECOVERY  (124-129) — entirely absent before
    # =====================================================================

    _c(
        chunk_id="ssc2026_s124_facilitate_assessment",
        content=(
            "Health systems should facilitate assessment and follow-up for physical, "
            "cognitive, and emotional problems after hospital discharge for sepsis or "
            "septic shock."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Long-Term Outcomes and Recovery — statement 124",
        statement_number=124,
        recommendation_strength=RS.GOOD_PRACTICE_STATEMENT,
        certainty_of_evidence=CE.NOT_GRADED,
        keywords=["long-term outcomes", "physical", "cognitive", "emotional",
                  "post-discharge assessment", "recovery"],
    ),

    _c(
        chunk_id="ssc2026_s125_post_critical_illness_followup",
        content=(
            "For adult survivors of hospitalisation for sepsis or septic shock, "
            "offering post critical illness follow-up services is suggested. These "
            "services may vary in format, intensity, and duration depending on locally "
            "available resources and patient needs."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Long-Term Outcomes and Recovery — statement 125 (with Remark)",
        statement_number=125,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.LOW,
        keywords=["post critical illness", "follow-up services", "survivors",
                  "post-ICU clinic", "recovery"],
    ),

    _c(
        chunk_id="ssc2026_s126_physical_rehabilitation",
        content=(
            "For adult survivors of hospitalisation for sepsis or septic shock who "
            "received invasive mechanical ventilation for more than 48 hours, offering "
            "physical rehabilitation services after hospital discharge is suggested. "
            "Services may vary in format, intensity, and duration depending on locally "
            "available resources and patient needs."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Long-Term Outcomes and Recovery — statement 126 (with Remark)",
        statement_number=126,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.LOW,
        evidence_gap_note=(
            "THRESHOLD CHANGED FROM 2021. The 2021 statement referred survivors "
            "ventilated for more than 48 hours OR with an ICU stay over 72 hours. "
            "The 2026 statement specifies invasive mechanical ventilation for more "
            "than 48 hours."
        ),
        contains_dose_or_threshold=True,
        keywords=["physical rehabilitation", "48 hours", "mechanical ventilation",
                  "post-discharge", "physiotherapy", "ICU-acquired weakness"],
    ),

    _c(
        chunk_id="ssc2026_s127_mental_health_support",
        content=(
            "For adult survivors of hospitalisation for sepsis or septic shock, "
            "offering services that support mental health after hospital discharge is "
            "suggested. Services may vary in format, intensity, and duration depending "
            "on locally available resources and patient needs."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Long-Term Outcomes and Recovery — statement 127 (with Remark)",
        statement_number=127,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.LOW,
        keywords=["mental health", "psychological support", "PTSD", "depression",
                  "anxiety", "post-discharge", "survivors"],
    ),

    _c(
        chunk_id="ssc2026_s128_mental_health_referral",
        content=(
            "Adult survivors of hospitalisation for sepsis or septic shock who "
            "demonstrate clinical symptoms of mental health disorders should be "
            "referred to appropriate healthcare professionals for evaluation and "
            "management."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Long-Term Outcomes and Recovery — statement 128",
        statement_number=128,
        recommendation_strength=RS.GOOD_PRACTICE_STATEMENT,
        certainty_of_evidence=CE.NOT_GRADED,
        keywords=["mental health referral", "symptoms", "evaluation", "survivors",
                  "psychiatric"],
    ),

    _c(
        chunk_id="ssc2026_s129_cognitive_therapies",
        content=(
            "For adult survivors of hospitalisation for sepsis or septic shock, there "
            "is insufficient evidence to issue a recommendation regarding "
            "cognition-targeted therapies versus usual care. Where cognition-targeted "
            "therapies are being used, it is reasonable to continue using them as they "
            "are likely acceptable and feasible."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Long-Term Outcomes and Recovery — statement 129 (with Remark)",
        statement_number=129,
        recommendation_strength=RS.INSUFFICIENT_EVIDENCE,
        certainty_of_evidence=CE.NOT_GRADED,
        evidence_gap_note=(
            "No recommendation either way, BUT the source adds that where such "
            "therapies are already in use it is reasonable to continue. That "
            "qualifier is part of the statement and should not be dropped."
        ),
        keywords=["cognitive therapy", "cognition-targeted", "cognitive impairment",
                  "rehabilitation", "insufficient evidence"],
    ),
]
