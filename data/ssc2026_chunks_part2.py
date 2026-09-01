"""
SSC 2026 — Clinical Protocol Chunks, part 2
============================================

Continuation of data/ssc2026_chunks.py. Same source, same conventions.

Prescott HC, Antonelli M, Alhazzani W, et al. Surviving Sepsis Campaign:
International Guidelines for Management of Sepsis and Septic Shock 2026.
Crit Care Med. 2026 Apr 1;54(4):725-812.

EXTRACTION NOTE
---------------
Statements 120-129 (including the entire LONG-TERM OUTCOMES AND RECOVERY
section) were initially missed. Page 10 of the PDF carries the tail of
Table 1 as an image while ALSO having a text layer of methods prose. The
extraction script classified it as "text, no OCR needed" and skipped it —
silently. Nothing failed and nothing warned; the statements simply were not
there. detect_pages_needing_ocr() now handles mixed pages.

All chunks here are EXTRACTION_VERIFIED: read from the page images and
cross-checked, but NOT clinically reviewed.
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
    """Defaults shared by every chunk in this file."""
    kw.setdefault("unit", "ICU")
    kw.setdefault("age_group", "adult")
    kw.setdefault("source_name", SSC)
    kw.setdefault("source_url", SSC_URL)
    kw.setdefault("review_status", V)
    return ProtocolChunk(**kw)


CHUNKS_PART2 = [

    # =====================================================================
    # SCREENING AND EARLY MANAGEMENT (remaining)
    # =====================================================================

    _c(
        chunk_id="ssc2026_s001_performance_improvement",
        content=(
            "For hospitals and health systems, SSC 2026 recommends using a "
            "performance improvement program for sepsis. This includes sepsis "
            "screening for acutely ill, high-risk patients; standard operating "
            "procedures for treatment; and implementation of sepsis quality "
            "improvement strategies. Programs and strategies may vary by setting "
            "and according to a hospital or health system's ability to implement them."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Screening and Early Management — statement 1",
        statement_number=1,
        recommendation_strength=RS.STRONG_FOR,
        certainty_of_evidence=CE.MODERATE,
        evidence_gap_note=(
            "Certainty differs by component in the source: moderate for screening "
            "and for quality improvement strategies, very low for standard "
            "operating procedures. Cite the component, not a single grade."
        ),
        keywords=["performance improvement", "quality improvement", "screening",
                  "standard operating procedures", "hospital program"],
    ),

    _c(
        chunk_id="ssc2026_s002_code_sepsis",
        content=(
            "For hospitals and health systems, using a 'code sepsis' or 'sepsis "
            "huddle' protocol is suggested over not using such a protocol. These "
            "involve a multidisciplinary team huddle at the bedside to discuss and "
            "expedite sepsis diagnosis and treatment following a positive sepsis screen."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Screening and Early Management — statement 2 (with Remark)",
        statement_number=2,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.LOW,
        keywords=["code sepsis", "sepsis huddle", "multidisciplinary", "bedside",
                  "positive screen"],
    ),

    _c(
        chunk_id="ssc2026_s003_prehospital_screening",
        content=(
            "In acutely ill adults en route to hospital by ambulance or flight, "
            "using a standard sepsis screening tool is suggested over not using a "
            "screening tool."
        ),
        condition="sepsis",
        unit="Prehospital",
        chunk_type=ChunkType.SCREENING_TOOL,
        applicable_setting=ApplicableSetting.PREHOSPITAL,
        source_section="Screening and Early Management — statement 3",
        statement_number=3,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.VERY_LOW,
        evidence_gap_note=(
            "SETTING: prehospital (ambulance or flight) only. The statement does "
            "not name a specific tool, and does not transfer to in-hospital or ICU "
            "screening — statement 4 covers acutely ill patients already in hospital."
        ),
        keywords=["prehospital", "ambulance", "flight", "screening tool",
                  "en route", "detect", "screen"],
    ),

    _c(
        chunk_id="ssc2026_s006_rapid_host_response",
        content=(
            "There is insufficient evidence to make a recommendation regarding the "
            "use of novel rapid host response diagnostics in sepsis."
        ),
        condition="sepsis",
        chunk_type=ChunkType.DIAGNOSTIC_CRITERION,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Screening and Early Management — statement 6",
        statement_number=6,
        recommendation_strength=RS.INSUFFICIENT_EVIDENCE,
        certainty_of_evidence=CE.NOT_GRADED,
        evidence_gap_note=(
            "The guideline explicitly declines to recommend for or against novel "
            "rapid host response diagnostics. Absence of a recommendation is not "
            "a recommendation against — do not present it as either."
        ),
        keywords=["host response", "rapid diagnostics", "novel diagnostics",
                  "biomarker", "insufficient evidence"],
    ),

    # =====================================================================
    # INFECTION (remaining)
    # =====================================================================

    _c(
        chunk_id="ssc2026_s019_rapid_assessment",
        content=(
            "Clinicians should perform a rapid assessment of the likelihood of "
            "infectious versus non-infectious causes of acute illness in adults with "
            "possible sepsis without shock."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Infection — statement 19",
        statement_number=19,
        recommendation_strength=RS.GOOD_PRACTICE_STATEMENT,
        certainty_of_evidence=CE.NOT_GRADED,
        keywords=["rapid assessment", "infectious", "non-infectious",
                  "differential", "possible sepsis"],
    ),

    _c(
        chunk_id="ssc2026_s020_defer_antimicrobials",
        content=(
            "For adults with a low likelihood of infection and without shock, "
            "deferring antimicrobial therapy while continuing to closely monitor the "
            "patient is suggested."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Infection — statement 20",
        statement_number=20,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.VERY_LOW,
        evidence_gap_note=(
            "Applies only when infection is UNLIKELY and there is NO shock. With "
            "shock or probable/definite sepsis, statements 16-18 require immediate "
            "antimicrobials. Confirm both conditions before deferring."
        ),
        keywords=["defer antimicrobials", "low likelihood", "without shock",
                  "close monitoring", "withhold antibiotics"],
    ),

    _c(
        chunk_id="ssc2026_s021_prehospital_antimicrobials",
        content=(
            "For adults with definite or probable sepsis and hypotension (i.e., "
            "septic shock) who have an anticipated time to in-hospital medical "
            "evaluation of over 60 minutes, administering antimicrobial therapy in "
            "the ambulance or during flight is suggested. Prehospital antibiotic "
            "delivery should only be implemented where a structured process is "
            "already in place to screen for sepsis in ambulance or flight."
        ),
        condition="septic_shock",
        unit="Prehospital",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.PREHOSPITAL,
        source_section="Infection — statement 21 (with Remark)",
        statement_number=21,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.VERY_LOW,
        evidence_gap_note=(
            "Conditional on BOTH an anticipated evaluation delay over 60 minutes "
            "AND an existing structured prehospital sepsis screening process. "
            "Without the screening process in place, the guideline does not support "
            "prehospital antibiotic administration."
        ),
        contains_dose_or_threshold=True,
        keywords=["prehospital antibiotics", "60 minutes", "ambulance", "flight",
                  "transport", "delay"],
    ),

    _c(
        chunk_id="ssc2026_s022_procalcitonin_initiation",
        content=(
            "For adults with possible or probable sepsis or septic shock, using "
            "clinical evaluation alone is suggested over procalcitonin plus clinical "
            "evaluation to decide whether to start antimicrobial therapy."
        ),
        condition="sepsis",
        chunk_type=ChunkType.DIAGNOSTIC_CRITERION,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Infection — statement 22",
        statement_number=22,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.VERY_LOW,
        evidence_gap_note=(
            "This concerns STARTING antimicrobials. Statement 40 addresses "
            "procalcitonin for deciding when to STOP therapy, and reaches a "
            "different conclusion. Do not conflate initiation with discontinuation."
        ),
        keywords=["procalcitonin", "clinical evaluation", "initiate antimicrobials",
                  "start antibiotics", "biomarker"],
    ),

    _c(
        chunk_id="ssc2026_s025_mdr_high_risk",
        content=(
            "For adults with sepsis or septic shock at high risk of infection with a "
            "specific multidrug resistant (MDR) pathogen, empirical antimicrobial "
            "therapy with coverage for that MDR pathogen is suggested. Risk factors "
            "include colonisation with the MDR pathogen of concern, previous "
            "infection with it, prolonged use of broad-spectrum antibiotics, and "
            "prolonged hospitalisation in a unit with a high prevalence of that pathogen."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Infection — statement 25 (with Remark)",
        statement_number=25,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.VERY_LOW,
        keywords=["MDR", "multidrug resistant", "empirical coverage", "colonisation",
                  "broad-spectrum", "risk factors"],
    ),

    _c(
        chunk_id="ssc2026_s026_mdr_low_risk",
        content=(
            "For adults with sepsis or septic shock at LOW risk of infection with a "
            "specific multidrug resistant (MDR) pathogen, empirical antimicrobial "
            "therapy with coverage for that MDR pathogen is suggested AGAINST."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Infection — statement 26",
        statement_number=26,
        recommendation_strength=RS.CONDITIONAL_AGAINST,
        certainty_of_evidence=CE.VERY_LOW,
        evidence_gap_note=(
            "This is a recommendation AGAINST. It is the mirror of statement 25, "
            "which is FOR MDR coverage in high-risk patients. Risk stratification "
            "determines which applies."
        ),
        keywords=["MDR", "low risk", "against MDR coverage", "empirical",
                  "antimicrobial stewardship"],
    ),

    _c(
        chunk_id="ssc2026_s027_empirical_antifungal",
        content=(
            "For adults with sepsis or septic shock, empirical antifungal therapy is "
            "suggested AGAINST. Empiric antifungal therapy should be considered on a "
            "case-by-case basis in selected patients with risk factors for fungal "
            "infection, including immunosuppression, prolonged antibiotic use, "
            "prolonged hospitalisation, and intra-abdominal source of infection."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Infection — statement 27 (with Remark)",
        statement_number=27,
        recommendation_strength=RS.CONDITIONAL_AGAINST,
        certainty_of_evidence=CE.LOW,
        evidence_gap_note=(
            "CHANGED FROM 2021. The 2021 guideline suggested empiric antifungals "
            "for patients at HIGH risk of fungal infection. The 2026 statement is a "
            "general suggestion against, with case-by-case consideration for "
            "specific risk factors."
        ),
        keywords=["antifungal", "empirical antifungal", "fungal infection",
                  "immunosuppression", "intra-abdominal"],
    ),

    _c(
        chunk_id="ssc2026_s028_no_anaerobic_coverage",
        content=(
            "For adults with sepsis or septic shock WITHOUT risk factors for "
            "anaerobic infection, an empiric antibiotic regimen without anaerobic "
            "coverage is suggested. Agents with anaerobic activity that are needed to "
            "cover possible MDR pathogens (for example piperacillin-tazobactam or "
            "carbapenems) are reasonable to use where alternative agents without "
            "anaerobic coverage are inadequate."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Infection — statement 28 (with Remark)",
        statement_number=28,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.VERY_LOW,
        keywords=["anaerobic coverage", "piperacillin-tazobactam", "carbapenem",
                  "empiric regimen", "no anaerobic risk"],
    ),

    _c(
        chunk_id="ssc2026_s029_anaerobic_coverage",
        content=(
            "For adults with sepsis or septic shock WITH specific risk factors for "
            "anaerobic infection, an empiric antibiotic regimen that includes "
            "anaerobic coverage is suggested. Risk factors include intra-abdominal or "
            "deep-seated gynaecological/obstetric source, necrotising soft tissue "
            "infection, head and neck infection, and CNS abscess or empyema."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Infection — statement 29 (with Remark)",
        statement_number=29,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.VERY_LOW,
        keywords=["anaerobic coverage", "intra-abdominal", "necrotising soft tissue",
                  "gynaecological", "CNS abscess", "empyema"],
    ),

    _c(
        chunk_id="ssc2026_s030_surveillance_cultures",
        content=(
            "There is insufficient evidence to make a recommendation regarding the "
            "use of departmental (i.e., ICU-wide) microbiological surveillance samples "
            "of the upper respiratory tract to guide empirical antimicrobial therapy."
        ),
        condition="sepsis",
        chunk_type=ChunkType.DIAGNOSTIC_CRITERION,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Infection — statement 30",
        statement_number=30,
        recommendation_strength=RS.INSUFFICIENT_EVIDENCE,
        certainty_of_evidence=CE.NOT_GRADED,
        keywords=["surveillance cultures", "respiratory tract", "ICU-wide",
                  "empirical therapy", "insufficient evidence"],
    ),

    _c(
        chunk_id="ssc2026_s031_rapid_diagnostic_tests",
        content=(
            "For adults with sepsis or septic shock, pathogen-specific rapid "
            "diagnostic tests are suggested on a case-by-case basis in selected "
            "patients, based on clinical features, local pathogen and resistance "
            "patterns, seasonality, availability of tests, and antibiotic stewardship "
            "guidance."
        ),
        condition="sepsis",
        chunk_type=ChunkType.DIAGNOSTIC_CRITERION,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Infection — statement 31",
        statement_number=31,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.LOW,
        keywords=["rapid diagnostic", "pathogen-specific", "resistance patterns",
                  "stewardship", "case-by-case"],
    ),

    _c(
        chunk_id="ssc2026_s032_candida_biomarkers_initiation",
        content=(
            "For adults with sepsis or septic shock, using Candida fungal biomarkers "
            "to guide INITIATION of empiric antifungal therapy is suggested AGAINST. "
            "Use may be considered case-by-case in selected patients at high risk of "
            "Candida infection, including those with immunosuppression, prolonged "
            "antibiotic exposure, prolonged hospitalisation, or an intra-abdominal source."
        ),
        condition="sepsis",
        chunk_type=ChunkType.DIAGNOSTIC_CRITERION,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Infection — statement 32 (with Remark)",
        statement_number=32,
        recommendation_strength=RS.CONDITIONAL_AGAINST,
        certainty_of_evidence=CE.LOW,
        evidence_gap_note=(
            "This concerns INITIATION. Statement 38 separately addresses Candida "
            "biomarkers for DISCONTINUATION of antifungal therapy. Confirm which "
            "decision is being made before applying either."
        ),
        keywords=["Candida", "fungal biomarker", "beta-D-glucan", "initiation",
                  "empiric antifungal"],
    ),

    _c(
        chunk_id="ssc2026_s034_tdm",
        content=(
            "For adults with sepsis or septic shock, antimicrobial therapeutic drug "
            "monitoring (TDM) is suggested on a case-by-case basis in selected "
            "patients, based on clinical features, local pathogen and resistance "
            "patterns, drug class, and availability of TDM."
        ),
        condition="sepsis",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Infection — statement 34",
        statement_number=34,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.VERY_LOW,
        evidence_gap_note=(
            "The 2021 guideline recommended optimising dosing on PK/PD principles "
            "as a best practice statement. The 2026 statement is narrower: "
            "case-by-case TDM, conditional, very low certainty."
        ),
        keywords=["TDM", "therapeutic drug monitoring", "dosing", "PK/PD",
                  "drug levels", "adjust dose"],
    ),

    _c(
        chunk_id="ssc2026_s035_reevaluate_diagnosis",
        content=(
            "Clinicians should continuously reevaluate patients, search for "
            "alternative diagnoses, and discontinue empiric antimicrobial therapy if "
            "an alternative cause of illness is demonstrated or strongly suspected in "
            "adults with suspected sepsis or septic shock but unconfirmed infection."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Infection — statement 35",
        statement_number=35,
        recommendation_strength=RS.GOOD_PRACTICE_STATEMENT,
        certainty_of_evidence=CE.NOT_GRADED,
        keywords=["reevaluate", "alternative diagnosis", "discontinue empiric",
                  "unconfirmed infection", "stewardship"],
    ),

    _c(
        chunk_id="ssc2026_s037_deescalation_no_pathogen",
        content=(
            "For adults with sepsis or septic shock, de-escalation of antimicrobial "
            "therapy is suggested over no de-escalation when no pathogens are "
            "identified on final culture results. De-escalation involves discontinuing "
            "unnecessary antimicrobial therapy or narrowing the spectrum of agents "
            "where appropriate."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Infection — statement 37 (with Remark)",
        statement_number=37,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.VERY_LOW,
        evidence_gap_note=(
            "This covers NEGATIVE cultures. Statement 36 covers de-escalation when "
            "a pathogen IS identified with a susceptibility profile, and carries a "
            "STRONG recommendation. Different scenarios, different strength."
        ),
        keywords=["de-escalation", "negative cultures", "no pathogen identified",
                  "narrow spectrum", "stewardship"],
    ),

    _c(
        chunk_id="ssc2026_s038_candida_biomarkers_discontinuation",
        content=(
            "For adults with sepsis or septic shock receiving empiric antifungal "
            "therapy, using Candida fungal biomarkers to guide DISCONTINUATION of "
            "that therapy is suggested AGAINST. Use may be considered case-by-case in "
            "clinically improving selected patients at high risk of Candida infection."
        ),
        condition="sepsis",
        chunk_type=ChunkType.DIAGNOSTIC_CRITERION,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Infection — statement 38 (with Remark)",
        statement_number=38,
        recommendation_strength=RS.CONDITIONAL_AGAINST,
        certainty_of_evidence=CE.LOW,
        keywords=["Candida", "fungal biomarker", "discontinuation", "stop antifungal",
                  "de-escalation"],
    ),

    _c(
        chunk_id="ssc2026_s039_shorter_duration",
        content=(
            "For adults with an initial diagnosis of sepsis or septic shock and "
            "adequate source control, a shorter rather than longer duration of "
            "antimicrobial therapy is suggested."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Infection — statement 39",
        statement_number=39,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.VERY_LOW,
        evidence_gap_note=(
            "Conditional on ADEQUATE SOURCE CONTROL. The statement does not "
            "specify a number of days — 'shorter' is relative and depends on "
            "syndrome and organism."
        ),
        keywords=["duration", "shorter course", "antimicrobial duration",
                  "source control", "stop antibiotics"],
    ),

    _c(
        chunk_id="ssc2026_s040_procalcitonin_discontinuation",
        content=(
            "For adults with an initial diagnosis of sepsis or septic shock and "
            "adequate source control, where the optimal duration of therapy is "
            "unclear, using procalcitonin AND clinical evaluation to decide when to "
            "discontinue antimicrobial therapy is suggested over clinical evaluation "
            "alone."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Infection — statement 40",
        statement_number=40,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.LOW,
        evidence_gap_note=(
            "This is procalcitonin for STOPPING therapy, and it is FOR. Statement "
            "22 addresses procalcitonin for STARTING therapy and suggests clinical "
            "evaluation alone. The direction differs by decision — do not merge them."
        ),
        keywords=["procalcitonin", "discontinue", "stop antibiotics", "duration",
                  "de-escalation"],
    ),

    _c(
        chunk_id="ssc2026_s041_sdd",
        content=(
            "In mechanically ventilated adults with sepsis or septic shock in units "
            "with a low prevalence of antimicrobial resistance, selective "
            "decontamination of the digestive tract (SDD) is suggested."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Infection — statement 41",
        statement_number=41,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.MODERATE,
        evidence_gap_note=(
            "Conditional on TWO things: mechanical ventilation AND a unit with LOW "
            "prevalence of antimicrobial resistance. Local resistance epidemiology "
            "determines whether this applies."
        ),
        keywords=["SDD", "selective decontamination", "digestive tract",
                  "mechanically ventilated", "resistance prevalence"],
    ),
]
