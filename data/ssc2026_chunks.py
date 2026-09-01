"""
SSC 2026 — Clinical Protocol Chunks
====================================

SOURCE
------
Prescott HC, Antonelli M, Alhazzani W, et al. Surviving Sepsis Campaign:
International Guidelines for Management of Sepsis and Septic Shock 2026.
Crit Care Med. 2026 Apr 1;54(4):725-812.
doi: 10.1097/CCM.0000000000007075   PMID: 41869847

Joint guidelines of ESICM (European Society of Intensive Care Medicine) and
SCCM (Society of Critical Care Medicine) — confirmed by Dr. Huda Alfoudri.

SCCM page:
https://sccm.org/survivingsepsiscampaign/guidelines-and-resources/surviving-sepsis-campaign-adult-guidelines

HOW THIS CONTENT WAS PRODUCED
-----------------------------
Table 1 of SSC 2026 (the table of all 129 statements) is embedded as IMAGES,
not text. It was rasterised at 300 dpi and OCR'd, then every numeric value in
the OCR output was compared against the page images. See OCR_AUDIT.md.

Statement text below is written as a clinical summary in plain wording, with
the statement number and source link recorded so any user can verify against
the original guideline. Numbers, thresholds, and drug names are reproduced
exactly as they appear in the source.

OCR CORRECTIONS APPLIED (7 total, all confirmed against page images)
--------------------------------------------------------------------
    stmt 66   OCR read "= 96"        corrected to  SpO2 >= 96
    stmt 92   OCR read "=180"        corrected to  glucose >= 180 mg/dL
    stmt 96   OCR read "pH <7.2"     corrected to  pH <= 7.2
    stmt 73   OCR read "30 cm HO"    corrected to  30 cmH2O
    stmt 10   OCR read "kg/m?"       corrected to  kg/m2
    stmt 67   OCR read "PaO./FiOz"   corrected to  PaO2/FiO2
    stmt 14   range truncated to 65  corrected to  60-65 mmHg

REVIEW STATUS
-------------
All chunks are EXTRACTION_VERIFIED: extracted from the source and checked
against the page images for OCR error, but NOT yet reviewed by a physician.
Clinical sign-off is a separate step. Do not present these as physician-
validated until reviewing_physician and last_reviewed_date are populated.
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
SEPSIS3_URL = "https://jamanetwork.com/journals/jama/fullarticle/2492881"
SCREEN_URL = "https://pubmed.ncbi.nlm.nih.gov/39658862/"

VERIFIED = ReviewStatus.EXTRACTION_VERIFIED


CHUNKS = [

    # =====================================================================
    # SCREENING AND EARLY MANAGEMENT
    # =====================================================================

    ProtocolChunk(
        chunk_id="ssc2026_s004_screening_tool",
        content=(
            "For acutely ill patients in hospital, SSC 2026 recommends using NEWS, "
            "NEWS2, MEWS, or SIRS rather than qSOFA as a single tool to screen for "
            "sepsis. qSOFA is specifically not recommended as a standalone screening "
            "tool in this setting."
        ),
        condition="sepsis",
        unit="Hospital",
        age_group="adult",
        chunk_type=ChunkType.SCREENING_TOOL,
        applicable_setting=ApplicableSetting.WARD_PRE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Screening and Early Management — statement 4",
        statement_number=4,
        recommendation_strength=RecommendationStrength.STRONG_FOR,
        certainty_of_evidence=CertaintyOfEvidence.MODERATE,
        review_status=VERIFIED,
        evidence_gap_note=(
            "SCREENING TOOL — SETTING LIMITED. This applies to acutely ill patients "
            "on hospital wards, i.e. detecting sepsis before ICU admission. It is not "
            "a tool for detecting deterioration in a patient already in the ICU. "
            "Per physician review (Dr. Abdulrahman Al-Faris), there is no established "
            "validated early-detection tool for use inside the ICU; practice there "
            "relies on a combination of clinical judgement, labs, haemodynamics, and "
            "VAP/CLABSI surveillance."
        ),
        contains_dose_or_threshold=False,
        keywords=["NEWS", "NEWS2", "MEWS", "SIRS", "qSOFA", "screening",
                  "detect", "detection", "early detection", "recognize",
                  "recognition", "identify", "screen"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s005_no_single_biomarker",
        content=(
            "Sepsis is a clinical diagnosis. It should not be ruled in or ruled out "
            "on the basis of a single biomarker or diagnostic test."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.DIAGNOSTIC_CRITERION,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Screening and Early Management — statement 5",
        statement_number=5,
        recommendation_strength=RecommendationStrength.GOOD_PRACTICE_STATEMENT,
        certainty_of_evidence=CertaintyOfEvidence.NOT_GRADED,
        review_status=VERIFIED,
        contains_dose_or_threshold=False,
        keywords=["biomarker", "clinical diagnosis", "diagnostic test",
                  "detect", "detection", "diagnose", "rule in", "rule out",
                  "identify", "recognition"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s007_blood_cultures",
        content=(
            "For adults with possible, probable, or definite sepsis or septic shock, "
            "blood cultures should be collected as soon as possible and ideally "
            "before antimicrobial therapy is administered."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Screening and Early Management — statement 7",
        statement_number=7,
        recommendation_strength=RecommendationStrength.STRONG_FOR,
        certainty_of_evidence=CertaintyOfEvidence.LOW,
        review_status=VERIFIED,
        contains_dose_or_threshold=False,
        keywords=["blood cultures", "before antimicrobial"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s008_lactate",
        content=(
            "For adults with possible or probable sepsis or septic shock, blood "
            "lactate should be measured. Fluid administration should be individualised "
            "after the initial fluid bolus, guided by monitoring lactate decrement — "
            "not by continuing fluids until lactate normalises."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.MONITORING_PARAMETER,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Screening and Early Management — statement 8 (with Remark)",
        statement_number=8,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.LOW,
        review_status=VERIFIED,
        contains_dose_or_threshold=False,
        keywords=["lactate", "lactate decrement", "lactate normalization"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s009_medical_emergency",
        content=(
            "Sepsis and septic shock are medical emergencies. Treatment and "
            "resuscitation should begin immediately."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Screening and Early Management — statement 9",
        statement_number=9,
        recommendation_strength=RecommendationStrength.GOOD_PRACTICE_STATEMENT,
        certainty_of_evidence=CertaintyOfEvidence.NOT_GRADED,
        review_status=VERIFIED,
        contains_dose_or_threshold=False,
        keywords=["medical emergency", "immediate resuscitation"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s010_initial_fluids",
        content=(
            "For adults with sepsis-induced hypoperfusion or septic shock, administer "
            "at least 30 mL/kg of intravenous crystalloid within the first 3 hours. "
            "Consideration should be given to individual patient characteristics and "
            "context when selecting the initial fluid volume. Frequent, ongoing "
            "reassessment is required to avoid both under- and over-resuscitation. "
            "Weight-based volume should be calculated on actual body weight, or on "
            "adjusted or ideal body weight in patients with BMI > 30 kg/m2."
        ),
        condition="septic_shock",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Screening and Early Management — statement 10 (with 3 Remarks)",
        statement_number=10,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.LOW,
        review_status=VERIFIED,
        ocr_correction_note="OCR read 'kg/m?' — corrected to kg/m2 against page image.",
        contains_dose_or_threshold=True,
        keywords=["30 mL/kg", "3 hours", "crystalloid", "BMI", "30 kg/m2",
                  "ideal body weight", "actual body weight", "fluids",
                  "fluid volume", "amount of fluid", "amounts", "how much fluid",
                  "initial fluid", "resuscitation"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s011_fluid_then_vasopressor",
        content=(
            "For adults with sepsis-induced hypotension, give an initial intravenous "
            "crystalloid fluid bolus, followed by vasopressor support if hypotension "
            "persists. In unstable septic shock, immediate concurrent administration "
            "of vasopressors together with crystalloid may be warranted on a "
            "case-by-case basis. Instability should be determined by physical "
            "examination; suggestive features include severely reduced blood pressure, "
            "mottled skin, ashen appearance, cyanosis or decreased oxygen saturation, "
            "tachycardia, and altered mentation."
        ),
        condition="septic_shock",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Screening and Early Management — statement 11 (with Remark)",
        statement_number=11,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.VERY_LOW,
        review_status=VERIFIED,
        contains_dose_or_threshold=False,
        keywords=["fluid bolus", "vasopressor", "unstable shock", "mottled skin",
                  "altered mentation"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s012_peripheral_vasopressors",
        content=(
            "In adults with septic shock, start vasopressors peripherally to restore "
            "mean arterial pressure rather than delaying initiation until central "
            "venous access is secured. The guideline notes that data are insufficient "
            "to recommend a specific duration of peripheral use, dose, or access route "
            "(peripheral line size or anatomic location); midline catheters were not "
            "considered."
        ),
        condition="septic_shock",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Screening and Early Management — statement 12 (with Remark)",
        statement_number=12,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.VERY_LOW,
        review_status=VERIFIED,
        evidence_gap_note=(
            "The guideline explicitly states data are insufficient to recommend a "
            "duration, dose, or access route for peripheral vasopressor use. Do not "
            "infer a specific peripheral protocol from this statement."
        ),
        contains_dose_or_threshold=False,
        keywords=["peripheral vasopressor", "central venous access", "MAP"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s013_map_target",
        content=(
            "For adults with septic shock, an initial mean arterial pressure (MAP) "
            "target of 65 mmHg is recommended over higher MAP targets. In practice it "
            "is not feasible to hold MAP at exactly 65 mmHg, so a reasonable range "
            "(for example, within 5 mmHg) should be used, with vasopressors titrated "
            "to maintain MAP within that range."
        ),
        condition="septic_shock",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Screening and Early Management — statement 13 (with Remark)",
        statement_number=13,
        recommendation_strength=RecommendationStrength.STRONG_FOR,
        certainty_of_evidence=CertaintyOfEvidence.MODERATE,
        review_status=VERIFIED,
        contains_dose_or_threshold=True,
        keywords=["MAP", "65 mmHg", "5 mmHg", "titrate", "mean arterial pressure"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s014_map_target_elderly",
        content=(
            "For adults with septic shock aged 65 years or older, an initial MAP range "
            "of 60-65 mmHg is suggested over higher ranges."
        ),
        condition="septic_shock",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Screening and Early Management — statement 14",
        statement_number=14,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.LOW,
        review_status=VERIFIED,
        ocr_correction_note=(
            "Value-extraction captured only '65 mmHg'; the source range is 60-65 mmHg. "
            "Corrected against page image."
        ),
        contains_dose_or_threshold=True,
        keywords=["MAP", "60-65 mmHg", "65 years", "elderly", "aged 65 or older"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s015_icu_admission",
        content=(
            "For adults with sepsis or septic shock who require ICU admission, "
            "admission to the ICU within 6 hours is suggested."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.WARD_PRE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Screening and Early Management — statement 15",
        statement_number=15,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.LOW,
        review_status=VERIFIED,
        contains_dose_or_threshold=True,
        keywords=["ICU admission", "6 hours"],
    ),

    # =====================================================================
    # INFECTION
    # =====================================================================

    ProtocolChunk(
        chunk_id="ssc2026_s016_antimicrobials_shock",
        content=(
            "For adults with possible, probable, or definite septic shock, administer "
            "antimicrobial therapy immediately, ideally within 1 hour of recognition."
        ),
        condition="septic_shock",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Infection — statement 16",
        statement_number=16,
        recommendation_strength=RecommendationStrength.STRONG_FOR,
        certainty_of_evidence=CertaintyOfEvidence.VERY_LOW,
        review_status=VERIFIED,
        contains_dose_or_threshold=True,
        keywords=["antimicrobial", "1 hour", "septic shock", "antibiotics"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s017_antimicrobials_sepsis",
        content=(
            "For adults with probable or definite sepsis, administer antimicrobial "
            "therapy immediately, ideally within 1 hour of recognition."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Infection — statement 17",
        statement_number=17,
        recommendation_strength=RecommendationStrength.STRONG_FOR,
        certainty_of_evidence=CertaintyOfEvidence.VERY_LOW,
        review_status=VERIFIED,
        contains_dose_or_threshold=True,
        keywords=["antimicrobial", "1 hour", "sepsis", "antibiotics"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s018_antimicrobials_possible_sepsis",
        content=(
            "For adults with possible sepsis without shock, a time-limited course of "
            "rapid investigation is suggested. If concern for infection persists, "
            "administer antimicrobial therapy within 3 hours from the time sepsis was "
            "first suspected."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Infection — statement 18",
        statement_number=18,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.VERY_LOW,
        review_status=VERIFIED,
        contains_dose_or_threshold=True,
        keywords=["antimicrobial", "3 hours", "possible sepsis", "without shock",
                  "time-limited investigation"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s023_source_control_assessment",
        content=(
            "Adults with sepsis or septic shock should be rapidly evaluated for "
            "specific anatomical diagnoses or sources of infection that require "
            "emergent source control."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Infection — statement 23",
        statement_number=23,
        recommendation_strength=RecommendationStrength.GOOD_PRACTICE_STATEMENT,
        certainty_of_evidence=CertaintyOfEvidence.NOT_GRADED,
        review_status=VERIFIED,
        contains_dose_or_threshold=False,
        keywords=["source control", "anatomical diagnosis", "emergent"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s024_source_control_timing",
        content=(
            "For adults with sepsis or septic shock and a specific anatomical diagnosis "
            "or source of infection requiring source control, early source control is "
            "suggested over late source control, ideally within 6 hours."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Infection — statement 24",
        statement_number=24,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.VERY_LOW,
        review_status=VERIFIED,
        contains_dose_or_threshold=True,
        keywords=["source control", "6 hours", "early source control",
                  "source control timing", "drainage", "debridement"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s033_beta_lactam_infusion",
        content=(
            "For adults with sepsis or septic shock, prolonged infusion of beta-lactams "
            "for maintenance dosing (after an initial loading dose) is recommended over "
            "bolus administration."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Infection — statement 33",
        statement_number=33,
        recommendation_strength=RecommendationStrength.STRONG_FOR,
        certainty_of_evidence=CertaintyOfEvidence.MODERATE,
        review_status=VERIFIED,
        contains_dose_or_threshold=False,
        keywords=["beta-lactam", "prolonged infusion", "loading dose", "bolus"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s036_deescalation",
        content=(
            "For adults with sepsis or septic shock, de-escalation of antimicrobial "
            "therapy is recommended over no de-escalation once a confirmed "
            "microbiological diagnosis and susceptibility profile are available. "
            "De-escalation means discontinuing unnecessary antimicrobial therapy or "
            "narrowing the spectrum of agents where appropriate."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Infection — statement 36 (with Remark)",
        statement_number=36,
        recommendation_strength=RecommendationStrength.STRONG_FOR,
        certainty_of_evidence=CertaintyOfEvidence.VERY_LOW,
        review_status=VERIFIED,
        contains_dose_or_threshold=False,
        keywords=["de-escalation", "susceptibility", "narrowing spectrum",
                  "antimicrobial stewardship"],
    ),

    # =====================================================================
    # HEMODYNAMIC MANAGEMENT
    # =====================================================================

    ProtocolChunk(
        chunk_id="ssc2026_s043_crystalloids_first_line",
        content=(
            "For adults with sepsis or septic shock, crystalloids are recommended as "
            "the first-line fluid for resuscitation."
        ),
        condition="septic_shock",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Hemodynamic Management — statement 43",
        statement_number=43,
        recommendation_strength=RecommendationStrength.STRONG_FOR,
        certainty_of_evidence=CertaintyOfEvidence.MODERATE,
        review_status=VERIFIED,
        contains_dose_or_threshold=False,
        keywords=["crystalloid", "first-line fluid", "resuscitation"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s044_balanced_crystalloids",
        content=(
            "For adults with sepsis or septic shock undergoing initial resuscitation, "
            "balanced crystalloids are suggested over 0.9% saline. For patients with "
            "sepsis and traumatic brain injury, 0.9% saline is suggested instead."
        ),
        condition="septic_shock",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Hemodynamic Management — statement 44 (with Remark)",
        statement_number=44,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.MODERATE,
        review_status=VERIFIED,
        contains_dose_or_threshold=True,
        keywords=["balanced crystalloid", "0.9% saline", "traumatic brain injury"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s048_ongoing_hypoperfusion",
        content=(
            "For adults with sepsis or septic shock who have already received fluid "
            "resuscitation with 30 mL/kg and still have persistent hypoperfusion, "
            "either a liberal or a restrictive fluid resuscitation strategy is "
            "suggested, based on individual patient and health system factors. "
            "Factors to consider include current clinical condition, chronic illness "
            "such as heart failure, and availability of monitored beds (a restrictive "
            "approach may necessitate vasopressor use)."
        ),
        condition="septic_shock",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Hemodynamic Management — statement 48 (with Remark)",
        statement_number=48,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.LOW,
        review_status=VERIFIED,
        contains_dose_or_threshold=True,
        keywords=["30 mL/kg", "persistent hypoperfusion", "liberal", "restrictive",
                  "fluid strategy"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s049_dynamic_measures",
        content=(
            "For adults with sepsis or septic shock, dynamic measures are suggested to "
            "guide initial fluid resuscitation, over physical examination or static "
            "measures alone. Dynamic measures include response to a passive leg raise "
            "or to a fluid bolus using stroke volume (SV), stroke volume variation "
            "(SVV), pulse pressure (PP), or pulse pressure variation (PPV)."
        ),
        condition="septic_shock",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.MONITORING_PARAMETER,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Hemodynamic Management — statement 49 (with Remark)",
        statement_number=49,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.LOW,
        review_status=VERIFIED,
        contains_dose_or_threshold=False,
        keywords=["dynamic measures", "passive leg raise", "stroke volume", "SVV",
                  "pulse pressure variation", "PPV"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s051_serial_lactate",
        content=(
            "For adults with sepsis and elevated lactate, or with septic shock, serial "
            "lactate measurements are suggested to guide resuscitation. Fluid "
            "administration should be individualised after the initial bolus and guided "
            "by lactate decrement, rather than continuing fluids until lactate "
            "normalises."
        ),
        condition="septic_shock",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.MONITORING_PARAMETER,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Hemodynamic Management — statement 51 (with Remark)",
        statement_number=51,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.LOW,
        review_status=VERIFIED,
        contains_dose_or_threshold=False,
        keywords=["serial lactate", "lactate clearance", "lactate decrement"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s052_capillary_refill",
        content=(
            "For adults with sepsis or septic shock, capillary refill time is suggested "
            "to guide resuscitation as an adjunct to other measures of perfusion."
        ),
        condition="septic_shock",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.MONITORING_PARAMETER,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Hemodynamic Management — statement 52",
        statement_number=52,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.LOW,
        review_status=VERIFIED,
        contains_dose_or_threshold=False,
        keywords=["capillary refill time", "perfusion", "adjunct"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s053_norepinephrine_first_line",
        content=(
            "For adults with septic shock, norepinephrine is recommended as the "
            "first-line vasopressor agent over dopamine, epinephrine, or selepressin."
        ),
        condition="septic_shock",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Hemodynamic Management — statement 53",
        statement_number=53,
        recommendation_strength=RecommendationStrength.STRONG_FOR,
        certainty_of_evidence=CertaintyOfEvidence.HIGH,
        review_status=VERIFIED,
        evidence_gap_note=(
            "Certainty of evidence differs by comparator in the source: high for "
            "dopamine, moderate for epinephrine and selepressin. Verify the specific "
            "comparator when citing a certainty grade."
        ),
        contains_dose_or_threshold=False,
        keywords=["norepinephrine", "first-line", "vasopressor", "dopamine",
                  "epinephrine", "selepressin"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s055_norepi_over_vaso_angio",
        content=(
            "For adults with septic shock, norepinephrine is suggested as the "
            "first-line agent over vasopressin or angiotensin II."
        ),
        condition="septic_shock",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Hemodynamic Management — statement 55",
        statement_number=55,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.LOW,
        review_status=VERIFIED,
        contains_dose_or_threshold=False,
        keywords=["norepinephrine", "vasopressin", "angiotensin II", "first-line"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s056_add_vasopressin",
        content=(
            "For adults with septic shock on escalating doses of norepinephrine, adding "
            "vasopressin is suggested."
        ),
        condition="septic_shock",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Hemodynamic Management — statement 56",
        statement_number=56,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.MODERATE,
        review_status=VERIFIED,
        contains_dose_or_threshold=False,
        keywords=["vasopressin", "escalating norepinephrine", "second agent",
                  "escalation", "escalate", "add vasopressin"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s057_add_epinephrine",
        content=(
            "For adults with septic shock and inadequate MAP despite norepinephrine and "
            "vasopressin, adding epinephrine is suggested. Where vasopressin is not "
            "available, epinephrine can be added to norepinephrine alone."
        ),
        condition="septic_shock",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Hemodynamic Management — statement 57 (with Remark)",
        statement_number=57,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.VERY_LOW,
        review_status=VERIFIED,
        contains_dose_or_threshold=False,
        keywords=["epinephrine", "inadequate MAP", "refractory", "third agent",
                  "escalation", "escalate", "refractory shock", "add agent"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s058_cardiac_dysfunction_vasopressor",
        content=(
            "For adults with septic shock and concomitant cardiac dysfunction, either "
            "norepinephrine or epinephrine is suggested as the first-line vasopressor. "
            "Norepinephrine may be preferred in patients with tachyarrhythmia or "
            "significant sinus tachycardia; epinephrine may be preferred in patients "
            "with bradyarrhythmia or significant sinus bradycardia."
        ),
        condition="septic_shock",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Hemodynamic Management — statement 58 (with Remark)",
        statement_number=58,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.VERY_LOW,
        review_status=VERIFIED,
        contains_dose_or_threshold=False,
        keywords=["cardiac dysfunction", "septic cardiomyopathy", "norepinephrine",
                  "epinephrine", "tachyarrhythmia", "bradyarrhythmia",
                  "cardiomyopathy", "myocardial", "detect", "cardiac"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s060_inotropes",
        content=(
            "For adults with septic shock and cardiac dysfunction with persistent "
            "hypoperfusion despite adequate fluid status and arterial blood pressure, "
            "inotropes are suggested over no inotropes. For patients requiring "
            "vasopressors to maintain target MAP, inotropes should be used in addition "
            "to — not instead of — vasopressors."
        ),
        condition="septic_shock",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Hemodynamic Management — statement 60 (with Remark)",
        statement_number=60,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.VERY_LOW,
        review_status=VERIFIED,
        contains_dose_or_threshold=False,
        keywords=["inotrope", "cardiac dysfunction", "persistent hypoperfusion",
                  "in addition to vasopressors"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s061_dobutamine",
        content=(
            "For adults with septic shock with persistent hypoperfusion and cardiac "
            "dysfunction despite adequate fluid resuscitation and arterial blood "
            "pressure, adding dobutamine to norepinephrine, or using epinephrine alone, "
            "is suggested. Data were insufficient to make a recommendation for "
            "dobutamine versus milrinone."
        ),
        condition="septic_shock",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Hemodynamic Management — statement 61 (with Remark)",
        statement_number=61,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.VERY_LOW,
        review_status=VERIFIED,
        evidence_gap_note=(
            "The guideline states data were insufficient to recommend dobutamine over "
            "milrinone or vice versa. Do not infer a preference between them."
        ),
        contains_dose_or_threshold=False,
        keywords=["dobutamine", "milrinone", "epinephrine", "cardiac dysfunction"],
    ),

    # =====================================================================
    # RESPIRATORY SUPPORT
    # =====================================================================

    ProtocolChunk(
        chunk_id="ssc2026_s066_oxygen_target",
        content=(
            "For adults with sepsis and acute hypoxaemic respiratory failure, titrating "
            "FiO2 to target either higher, more liberal oxygen levels or lower, "
            "conservative levels is suggested, depending on patient factors and "
            "resource limitations. Across the informing trials, most used a lower "
            "target of approximately 90-93% SpO2 and a higher target of SpO2 >= 96. "
            "In panellists' own practice, they target SpO2 between 90% (IQR 90-92%) "
            "and 96% (IQR 94-98%) for these patients."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.MONITORING_PARAMETER,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Respiratory Support — statement 66 (with 2 Remarks)",
        statement_number=66,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.LOW,
        review_status=VERIFIED,
        ocr_correction_note=(
            "OCR read 'SpO2 = 96' — the source image shows 'SpO2 >= 96'. Corrected. "
            "This inverted the meaning of the upper target from a floor to a fixed value."
        ),
        contains_dose_or_threshold=True,
        keywords=["SpO2", "FiO2", "90-93%", "96", "90-92%", "94-98%", "oxygen target"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s067_hfnc",
        content=(
            "For adults with sepsis and acute hypoxaemic respiratory failure, high flow "
            "nasal cannula (HFNC) therapy is suggested over conventional oxygen therapy. "
            "This applies to patients with a PaO2/FiO2 ratio <200 or an SpO2/FiO2 ratio "
            "<235."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Respiratory Support — statement 67 (with Remark)",
        statement_number=67,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.VERY_LOW,
        review_status=VERIFIED,
        ocr_correction_note=(
            "OCR mangled the subscripts ('PaO./FiOz', 'SpO,/FiOz'). Corrected to "
            "PaO2/FiO2 and SpO2/FiO2. The numeric thresholds 200 and 235 were correct."
        ),
        contains_dose_or_threshold=True,
        keywords=["HFNC", "high flow nasal cannula", "PaO2/FiO2", "200",
                  "SpO2/FiO2", "235"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s071_low_tidal_volume_ards",
        content=(
            "For adults with sepsis and ARDS, a low tidal volume ventilation strategy "
            "(6 mL/kg) is recommended over a high tidal volume strategy (> 10 mL/kg)."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Respiratory Support — statement 71",
        statement_number=71,
        recommendation_strength=RecommendationStrength.STRONG_FOR,
        certainty_of_evidence=CertaintyOfEvidence.HIGH,
        review_status=VERIFIED,
        contains_dose_or_threshold=True,
        keywords=["tidal volume", "6 mL/kg", "10 mL/kg", "ARDS", "low tidal volume"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s072_tidal_volume_no_ards",
        content=(
            "For adults with sepsis and acute hypoxaemic respiratory failure WITHOUT "
            "ARDS, a tidal volume of 6-8 mL/kg ideal body weight (IBW) is suggested "
            "over a lower tidal volume (4 to <6 mL/kg IBW). Patients should be screened "
            "regularly for development of ARDS, as ARDS diagnosis is often missed or "
            "delayed in practice."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Respiratory Support — statement 72 (with Remark)",
        statement_number=72,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.LOW,
        review_status=VERIFIED,
        evidence_gap_note=(
            "This applies to hypoxaemic respiratory failure WITHOUT ARDS. Statement 71 "
            "gives a different tidal volume target for patients WITH ARDS. Confirm ARDS "
            "status before applying either."
        ),
        contains_dose_or_threshold=True,
        keywords=["tidal volume", "6-8 mL/kg", "IBW", "ideal body weight",
                  "4 to <6 mL/kg", "without ARDS"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s073_plateau_pressure",
        content=(
            "For adults with sepsis and ARDS, an upper limit goal for plateau pressure "
            "of 30 cmH2O is recommended over higher plateau pressures."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Respiratory Support — statement 73",
        statement_number=73,
        recommendation_strength=RecommendationStrength.STRONG_FOR,
        certainty_of_evidence=CertaintyOfEvidence.HIGH,
        review_status=VERIFIED,
        ocr_correction_note=(
            "OCR read '30 cm HO' — the subscript in H2O was lost. Corrected to 30 cmH2O."
        ),
        contains_dose_or_threshold=True,
        keywords=["plateau pressure", "30 cmH2O", "ARDS", "upper limit"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s076_prone_ventilation",
        content=(
            "For adults with sepsis and moderate-severe ARDS, prone ventilation for "
            "greater than 12 hours daily is suggested."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Respiratory Support — statement 76",
        statement_number=76,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.MODERATE,
        review_status=VERIFIED,
        contains_dose_or_threshold=True,
        keywords=["prone ventilation", "12 hours", "moderate-severe ARDS", "proning"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s078_vv_ecmo",
        content=(
            "For adults with severe ARDS due to sepsis, veno-venous ECMO is suggested "
            "when conventional mechanical ventilation fails, in experienced centres "
            "with the infrastructure to support its use."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Respiratory Support — statement 78",
        statement_number=78,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.LOW,
        review_status=VERIFIED,
        evidence_gap_note=(
            "SSC 2026 addresses WHEN to consider veno-venous ECMO in severe ARDS due to "
            "sepsis. It does not provide ECMO flow rates, cannulation strategy, "
            "anticoagulation targets, or weaning criteria. Those are outside this "
            "knowledge base — do not infer them from this statement."
        ),
        contains_dose_or_threshold=False,
        keywords=["ECMO", "veno-venous", "VV-ECMO", "severe ARDS", "rescue"],
    ),

    # =====================================================================
    # ADDITIONAL AND ADJUNCTIVE THERAPIES
    # =====================================================================

    ProtocolChunk(
        chunk_id="ssc2026_s079_corticosteroids",
        content=(
            "For adults with septic shock, intravenous corticosteroids are suggested."
        ),
        condition="septic_shock",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Additional and Adjunctive Therapies — statement 79",
        statement_number=79,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.LOW,
        review_status=VERIFIED,
        evidence_gap_note=(
            "The statement establishes that IV corticosteroids are suggested in septic "
            "shock. It does not specify agent, dose, or duration in the table entry. "
            "Consult the full guideline text for dosing detail."
        ),
        contains_dose_or_threshold=False,
        keywords=["corticosteroids", "hydrocortisone", "steroids", "septic shock"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s087_stress_ulcer_prophylaxis",
        content=(
            "For adults with sepsis or septic shock who have risk factors for "
            "gastrointestinal bleeding, stress ulcer prophylaxis with proton-pump "
            "inhibitors is suggested over not using stress ulcer prophylaxis."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Additional and Adjunctive Therapies — statement 87",
        statement_number=87,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.MODERATE,
        review_status=VERIFIED,
        contains_dose_or_threshold=False,
        keywords=["stress ulcer prophylaxis", "proton-pump inhibitor", "PPI",
                  "GI bleeding"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s090_transfusion_strategy",
        content=(
            "For adults with sepsis or septic shock, a restrictive transfusion strategy "
            "is recommended over a liberal transfusion strategy."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Additional and Adjunctive Therapies — statement 90",
        statement_number=90,
        recommendation_strength=RecommendationStrength.STRONG_FOR,
        certainty_of_evidence=CertaintyOfEvidence.MODERATE,
        review_status=VERIFIED,
        contains_dose_or_threshold=False,
        keywords=["transfusion", "restrictive", "liberal", "haemoglobin threshold"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s091_enteral_nutrition",
        content=(
            "For adults with sepsis or septic shock, early initiation of enteral "
            "nutrition — within 72 hours — is suggested."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Additional and Adjunctive Therapies — statement 91",
        statement_number=91,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.VERY_LOW,
        review_status=VERIFIED,
        contains_dose_or_threshold=True,
        keywords=["enteral nutrition", "72 hours", "early enteral feeding",
                  "nutrition", "feeding"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s092_insulin_threshold",
        content=(
            "For adults with sepsis or septic shock, initiating insulin therapy at a "
            "glucose level of >= 180 mg/dL (10 mmol/L) is recommended."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Additional and Adjunctive Therapies — statement 92",
        statement_number=92,
        recommendation_strength=RecommendationStrength.STRONG_FOR,
        certainty_of_evidence=CertaintyOfEvidence.MODERATE,
        review_status=VERIFIED,
        ocr_correction_note=(
            "OCR read '=180 mg/dL' — the source image shows '>=180 mg/dL'. Corrected. "
            "Uncorrected, this would define a threshold that essentially never triggers."
        ),
        contains_dose_or_threshold=True,
        keywords=["insulin", "glucose", "180 mg/dL", "10 mmol/L", "glycaemic control"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s096_bicarbonate_threshold",
        content=(
            "For adults with septic shock, severe metabolic acidaemia (pH <= 7.2), and "
            "acute kidney injury (AKIN score 2 or 3), sodium bicarbonate therapy is "
            "suggested."
        ),
        condition="septic_shock",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Additional and Adjunctive Therapies — statement 96",
        statement_number=96,
        recommendation_strength=RecommendationStrength.CONDITIONAL_FOR,
        certainty_of_evidence=CertaintyOfEvidence.VERY_LOW,
        review_status=VERIFIED,
        ocr_correction_note=(
            "OCR read 'pH <7.2' — the source image shows 'pH <=7.2'. Corrected. "
            "The uncorrected form excludes a pH of exactly 7.2."
        ),
        evidence_gap_note=(
            "Statement 95 separately suggests AGAINST sodium bicarbonate for "
            "hypoperfusion-induced lactic acidaemia to improve haemodynamics or reduce "
            "vasopressor requirements. The two statements address different indications "
            "— do not conflate them."
        ),
        contains_dose_or_threshold=True,
        keywords=["sodium bicarbonate", "pH", "7.2", "AKIN", "metabolic acidaemia",
                  "acute kidney injury"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s097_vte_prophylaxis",
        content=(
            "For adults with sepsis or septic shock, pharmacologic venous "
            "thromboembolism (VTE) prophylaxis is recommended unless a contraindication "
            "exists."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Additional and Adjunctive Therapies — statement 97",
        statement_number=97,
        recommendation_strength=RecommendationStrength.STRONG_FOR,
        certainty_of_evidence=CertaintyOfEvidence.MODERATE,
        review_status=VERIFIED,
        contains_dose_or_threshold=False,
        keywords=["VTE prophylaxis", "venous thromboembolism", "contraindication"],
    ),

    ProtocolChunk(
        chunk_id="ssc2026_s098_lmwh",
        content=(
            "For adults with sepsis or septic shock, low molecular weight heparin is "
            "recommended over unfractionated heparin for VTE prophylaxis."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name=SSC,
        source_url=SSC_URL,
        source_section="Additional and Adjunctive Therapies — statement 98",
        statement_number=98,
        recommendation_strength=RecommendationStrength.STRONG_FOR,
        certainty_of_evidence=CertaintyOfEvidence.MODERATE,
        review_status=VERIFIED,
        contains_dose_or_threshold=False,
        keywords=["LMWH", "low molecular weight heparin", "unfractionated heparin",
                  "VTE prophylaxis"],
    ),

    # =====================================================================
    # SUPPORTING DEFINITIONS AND SCREENING EVIDENCE (non-SSC sources)
    # =====================================================================

    ProtocolChunk(
        chunk_id="sepsis3_septic_shock_definition",
        content=(
            "Septic shock (Sepsis-3 consensus definition) is a subset of sepsis with "
            "circulatory, cellular, and metabolic abnormalities profound enough to "
            "substantially increase mortality. Clinical criteria: persisting hypotension "
            "requiring vasopressors to maintain mean arterial pressure >= 65 mmHg, AND "
            "serum lactate > 2 mmol/L despite adequate fluid resuscitation."
        ),
        condition="septic_shock",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.DIAGNOSTIC_CRITERION,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_name="Sepsis-3 Consensus Definitions (Singer M, et al. JAMA 2016)",
        source_url=SEPSIS3_URL,
        source_section="Clinical Criteria for Septic Shock",
        recommendation_strength=RecommendationStrength.NOT_APPLICABLE,
        certainty_of_evidence=CertaintyOfEvidence.NOT_GRADED,
        review_status=VERIFIED,
        contains_dose_or_threshold=True,
        keywords=["septic shock", "definition", "MAP", "65 mmHg", "lactate",
                  "2 mmol/L", "Sepsis-3", "diagnose", "diagnosis", "criteria",
                  "differentiate", "distinguish", "shock", "types of shock",
                  "identify", "define"],
    ),

    ProtocolChunk(
        chunk_id="screen_trial_ward_qsofa",
        content=(
            "The SCREEN trial, a stepped-wedge cluster randomised trial in 60,055 ward "
            "patients, evaluated an electronic sepsis screening alert. The alert fired "
            "when 2 or more qSOFA components were met within a 12-hour window: systolic "
            "blood pressure <= 100 mmHg, respiratory rate >= 22 breaths/min, or Glasgow "
            "Coma Scale < 15. Implementation with staff education and feedback was "
            "associated with lower 90-day in-hospital mortality (adjusted risk ratio "
            "0.85; 95% CI, 0.77-0.93)."
        ),
        condition="sepsis",
        unit="Ward",
        age_group="adult",
        chunk_type=ChunkType.SCREENING_TOOL,
        applicable_setting=ApplicableSetting.WARD_PRE_ICU,
        source_name="SCREEN Trial (Arabi YM, et al. JAMA 2025;333(9):763-773)",
        source_url=SCREEN_URL,
        source_section="Electronic qSOFA-based alert — ward patients",
        recommendation_strength=RecommendationStrength.NOT_APPLICABLE,
        certainty_of_evidence=CertaintyOfEvidence.NOT_GRADED,
        review_status=VERIFIED,
        evidence_gap_note=(
            "VALIDATED FOR WARD PATIENTS (outside the ICU) ONLY. This is a pre-ICU "
            "deterioration-detection tool. It is NOT established for detecting "
            "deterioration in patients already inside the ICU — do not extrapolate. "
            "Note also that SSC 2026 statement 4 recommends NEWS/NEWS2/MEWS/SIRS over "
            "qSOFA as a single screening tool for acutely ill hospital patients."
        ),
        contains_dose_or_threshold=True,
        keywords=["qSOFA", "SCREEN trial", "100 mmHg", "22 breaths", "Glasgow Coma Scale",
                  "GCS", "15", "electronic screening", "ward", "detect",
                  "detection", "early detection", "deterioration", "alert",
                  "screen", "recognize"],
    ),

    ProtocolChunk(
        chunk_id="sofa_scope_and_gap",
        content=(
            "The Sequential Organ Failure Assessment (SOFA) score grades dysfunction "
            "across six organ systems — respiratory, coagulation, hepatic, "
            "cardiovascular, central nervous system, and renal — each scored 0-4, for a "
            "total of 0-24. Daily SOFA scoring is used within the ICU to document and "
            "track severity of organ dysfunction over time."
        ),
        condition="sepsis",
        unit="ICU",
        age_group="adult",
        chunk_type=ChunkType.SCREENING_TOOL,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_name="SOFA score — organ dysfunction assessment (Vincent JL, et al. 1996)",
        source_url="https://pubmed.ncbi.nlm.nih.gov/8844239/",
        source_section="Organ dysfunction scoring",
        recommendation_strength=RecommendationStrength.NOT_APPLICABLE,
        certainty_of_evidence=CertaintyOfEvidence.NOT_GRADED,
        review_status=VERIFIED,
        evidence_gap_note=(
            "KNOWN EVIDENCE GAP. Daily SOFA is used INSIDE the ICU for severity "
            "documentation and tracking. Its use as an EARLY DETECTION or early-warning "
            "tool inside the ICU is NOT established, and per physician review "
            "(Dr. Abdulrahman Al-Faris) there is no robust published work supporting "
            "that use. Do not present SOFA as an early-warning system for ICU patients. "
            "Reported ICU practice for detecting deterioration is a combination of "
            "clinical judgement, laboratory trends, haemodynamics, and VAP/CLABSI "
            "surveillance."
        ),
        contains_dose_or_threshold=True,
        keywords=["SOFA", "organ dysfunction", "0-24", "six organ systems",
                  "daily SOFA", "severity documentation", "detect", "detection",
                  "early detection", "early warning", "deterioration",
                  "monitoring", "track"],
    ),
]
