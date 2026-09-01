"""
SSC 2026 — Clinical Protocol Chunks, part 3
============================================

Haemodynamic management and respiratory support — remaining statements.

Source and conventions as in ssc2026_chunks.py.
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


CHUNKS_PART3 = [

    # =====================================================================
    # HAEMODYNAMIC MANAGEMENT (remaining)
    # =====================================================================

    _c(
        chunk_id="ssc2026_s042_bp_monitoring",
        content=(
            "For adults with septic shock, either invasive or non-invasive blood "
            "pressure monitoring is suggested. Invasive monitoring is advised in "
            "patients who require intermediate-to-high dose vasopressors, escalating "
            "doses, or multiple vasopressors; who are receiving frequent arterial "
            "blood sampling; or whose non-invasive measurements are inconsistent on "
            "repeated assessment."
        ),
        condition="septic_shock",
        chunk_type=ChunkType.MONITORING_PARAMETER,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Hemodynamic Management — statement 42 (with Remark)",
        statement_number=42,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.VERY_LOW,
        evidence_gap_note=(
            "CHANGED FROM 2021, which suggested invasive arterial monitoring over "
            "non-invasive as soon as practical. The 2026 statement allows either, "
            "with invasive advised for specific situations listed in the remark."
        ),
        keywords=["blood pressure monitoring", "invasive", "non-invasive",
                  "arterial line", "arterial catheter"],
    ),

    _c(
        chunk_id="ssc2026_s045_albumin",
        content=(
            "For adults with sepsis or septic shock, crystalloids alone are suggested "
            "over crystalloids with supplemental albumin for fluid resuscitation. "
            "Supplemental albumin may be appropriate for patients who have already "
            "received large crystalloid volumes or who have cirrhosis. Supplemental "
            "albumin should be avoided in patients with traumatic brain injury."
        ),
        condition="septic_shock",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Hemodynamic Management — statement 45 (with Remark)",
        statement_number=45,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.MODERATE,
        evidence_gap_note=(
            "AVOID albumin in traumatic brain injury. Statement 44 separately "
            "suggests 0.9% saline over balanced crystalloids in TBI — both fluid "
            "choices change in that population."
        ),
        keywords=["albumin", "crystalloid alone", "cirrhosis", "large volumes",
                  "traumatic brain injury"],
    ),

    _c(
        chunk_id="ssc2026_s046_starches",
        content=(
            "For adults with sepsis or septic shock, using starches for resuscitation "
            "is RECOMMENDED AGAINST."
        ),
        condition="septic_shock",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Hemodynamic Management — statement 46",
        statement_number=46,
        recommendation_strength=RS.STRONG_AGAINST,
        certainty_of_evidence=CE.HIGH,
        evidence_gap_note=(
            "STRONG recommendation AGAINST with HIGH certainty — one of the few "
            "such statements in the guideline. This is not a conditional preference."
        ),
        keywords=["starches", "hydroxyethyl starch", "HES", "against", "avoid"],
    ),

    _c(
        chunk_id="ssc2026_s047_gelatin",
        content=(
            "For adults with sepsis and septic shock, using gelatin for resuscitation "
            "is suggested against."
        ),
        condition="septic_shock",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Hemodynamic Management — statement 47",
        statement_number=47,
        recommendation_strength=RS.CONDITIONAL_AGAINST,
        certainty_of_evidence=CE.MODERATE,
        keywords=["gelatin", "colloid", "against", "avoid", "resuscitation fluid"],
    ),

    _c(
        chunk_id="ssc2026_s050_cardiac_output_monitoring",
        content=(
            "For adults with septic shock, there is insufficient evidence to make a "
            "recommendation on using minimally invasive or non-invasive cardiac output "
            "monitoring in addition to usual care. Minimally invasive monitoring "
            "refers to devices requiring an arterial catheter; non-invasive refers to "
            "devices using bioreactance. Usual care refers to care without a pulmonary "
            "artery catheter. The use of critical care ultrasound was not evaluated."
        ),
        condition="septic_shock",
        chunk_type=ChunkType.MONITORING_PARAMETER,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Hemodynamic Management — statement 50 (with Remark)",
        statement_number=50,
        recommendation_strength=RS.INSUFFICIENT_EVIDENCE,
        certainty_of_evidence=CE.NOT_GRADED,
        evidence_gap_note=(
            "CRITICAL CARE ULTRASOUND WAS NOT EVALUATED by this statement. Its "
            "absence here is not a judgement on it. Do not read this as evidence "
            "for or against echocardiography or POCUS in septic shock."
        ),
        keywords=["cardiac output monitoring", "bioreactance", "pulmonary artery "
                  "catheter", "minimally invasive", "ultrasound", "POCUS"],
    ),

    _c(
        chunk_id="ssc2026_s054_terlipressin",
        content=(
            "For adults with septic shock, using terlipressin is suggested against."
        ),
        condition="septic_shock",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Hemodynamic Management — statement 54",
        statement_number=54,
        recommendation_strength=RS.CONDITIONAL_AGAINST,
        certainty_of_evidence=CE.LOW,
        keywords=["terlipressin", "against", "vasopressor", "avoid"],
    ),

    _c(
        chunk_id="ssc2026_s059_methylene_blue",
        content=(
            "For adults with refractory septic shock and escalating vasopressor "
            "requirements, there is insufficient evidence to make a recommendation on "
            "intravenous methylene blue. While methylene blue may improve blood "
            "pressure, there is insufficient evidence to determine whether its use as "
            "rescue therapy improves survival; some patients with potentially "
            "treatable disease may value a trial. In panellists' own practice, 69% "
            "'never' or 'almost never' use methylene blue as rescue therapy, 23% "
            "'sometimes', 6% 'usually', and 1.5% 'almost always'."
        ),
        condition="septic_shock",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Hemodynamic Management — statement 59 (with 2 Remarks)",
        statement_number=59,
        recommendation_strength=RS.INSUFFICIENT_EVIDENCE,
        certainty_of_evidence=CE.NOT_GRADED,
        evidence_gap_note=(
            "No recommendation either way. The panellist practice figures describe "
            "what experts do, not what the guideline advises — they are not a "
            "recommendation and should not be cited as one."
        ),
        contains_dose_or_threshold=True,
        keywords=["methylene blue", "refractory shock", "rescue therapy",
                  "escalating vasopressors", "insufficient evidence"],
    ),

    _c(
        chunk_id="ssc2026_s062_levosimendan",
        content=(
            "For adults with septic shock and cardiac dysfunction with persistent "
            "hypoperfusion despite adequate volume status and arterial blood pressure, "
            "using levosimendan is suggested against."
        ),
        condition="septic_shock",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Hemodynamic Management — statement 62",
        statement_number=62,
        recommendation_strength=RS.CONDITIONAL_AGAINST,
        certainty_of_evidence=CE.LOW,
        keywords=["levosimendan", "against", "inotrope", "cardiac dysfunction"],
    ),

    _c(
        chunk_id="ssc2026_s063_midodrine",
        content=(
            "For adults with septic shock and an ongoing requirement for vasopressors, "
            "there is insufficient evidence to make a recommendation on the use of "
            "oral midodrine."
        ),
        condition="septic_shock",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Hemodynamic Management — statement 63",
        statement_number=63,
        recommendation_strength=RS.INSUFFICIENT_EVIDENCE,
        certainty_of_evidence=CE.NOT_GRADED,
        keywords=["midodrine", "oral vasopressor", "weaning vasopressors",
                  "insufficient evidence"],
    ),

    _c(
        chunk_id="ssc2026_s064_beta_blockers",
        content=(
            "For adults with septic shock, using beta-blockers as a treatment for "
            "septic shock is suggested against. This is based on evidence for "
            "short-acting intravenous beta-blockers (esmolol and landiolol) "
            "prescribed for the treatment of septic shock."
        ),
        condition="septic_shock",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Hemodynamic Management — statement 64 (with Remark)",
        statement_number=64,
        recommendation_strength=RS.CONDITIONAL_AGAINST,
        certainty_of_evidence=CE.VERY_LOW,
        evidence_gap_note=(
            "Scope: beta-blockers given AS A TREATMENT FOR SEPTIC SHOCK, based on "
            "esmolol and landiolol data. This does not address continuation of "
            "chronic beta-blockade in a patient who was already taking it."
        ),
        keywords=["beta-blocker", "esmolol", "landiolol", "against",
                  "tachycardia", "heart rate control"],
    ),

    # =====================================================================
    # RESPIRATORY SUPPORT (remaining)
    # =====================================================================

    _c(
        chunk_id="ssc2026_s065_oxygenation_measurement",
        content=(
            "For adults with sepsis, measuring oxygenation by either pulse oximeter "
            "(SpO2) or arterial blood gas (SaO2) is suggested, in conjunction with "
            "physical examination and clinical acumen. Arterial blood gas is the gold "
            "standard for assessing oxygenation and provides additional information "
            "including pH, PaCO2, lactate, and bicarbonate; it is preferable when "
            "available. SpO2/FiO2 by pulse oximeter may substitute for the PaO2/FiO2 "
            "ratio, but is less accurate in patients in shock, with darker skin tones, "
            "and/or with oxygen saturations <90% or >97%."
        ),
        condition="sepsis",
        chunk_type=ChunkType.MONITORING_PARAMETER,
        applicable_setting=ApplicableSetting.ANY_SETTING,
        source_section="Respiratory Support — statement 65 (with Remark)",
        statement_number=65,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.VERY_LOW,
        evidence_gap_note=(
            "ACCURACY LIMITATION STATED IN THE SOURCE: pulse oximetry is less "
            "accurate in shock, in patients with darker skin tones, and at "
            "saturations below 90% or above 97%. This limitation must be conveyed "
            "whenever SpO2-based targets are discussed."
        ),
        contains_dose_or_threshold=True,
        keywords=["SpO2", "SaO2", "arterial blood gas", "pulse oximetry", "90%",
                  "97%", "darker skin", "PaO2/FiO2"],
    ),

    _c(
        chunk_id="ssc2026_s068_hfnc_vs_nippv",
        content=(
            "For adults with sepsis and acute hypoxaemic respiratory failure, using "
            "high flow nasal cannula (HFNC) as the initial therapy is suggested over "
            "non-invasive positive pressure ventilation."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Respiratory Support — statement 68",
        statement_number=68,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.LOW,
        keywords=["HFNC", "NIPPV", "non-invasive ventilation", "initial therapy",
                  "hypoxaemic respiratory failure"],
    ),

    _c(
        chunk_id="ssc2026_s069_hfnc_alone",
        content=(
            "For adults with sepsis and acute hypoxaemic respiratory failure, using "
            "high flow nasal cannula (HFNC) alone is suggested over high flow "
            "alternating with non-invasive positive pressure ventilation."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Respiratory Support — statement 69",
        statement_number=69,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.VERY_LOW,
        keywords=["HFNC", "alternating", "NIPPV", "high flow alone"],
    ),

    _c(
        chunk_id="ssc2026_s070_awake_proning",
        content=(
            "For adults with sepsis and acute hypoxaemic respiratory failure who are "
            "NOT intubated, a trial of awake proning is suggested. Duration and "
            "frequency depend on patient tolerance. Sedation should not be used for "
            "the purpose of promoting tolerance of proning in non-intubated patients."
        ),
        condition="sepsis",
        chunk_type=ChunkType.ALGORITHM_STEP,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Respiratory Support — statement 70 (with Remark)",
        statement_number=70,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.VERY_LOW,
        evidence_gap_note=(
            "EXPLICIT WARNING IN SOURCE: do not sedate a non-intubated patient to "
            "make them tolerate proning. Statement 76 covers proning in intubated "
            "patients with moderate-severe ARDS and is a different situation."
        ),
        keywords=["awake proning", "non-intubated", "prone position", "sedation",
                  "tolerance"],
    ),

    _c(
        chunk_id="ssc2026_s074_higher_peep",
        content=(
            "For adults with sepsis and moderate-severe ARDS, higher PEEP is "
            "suggested over lower PEEP."
        ),
        condition="sepsis",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Respiratory Support — statement 74",
        statement_number=74,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.MODERATE,
        evidence_gap_note=(
            "The statement gives a direction (higher over lower) but no numeric "
            "PEEP value. Statement 75 separately recommends AGAINST an incremental "
            "PEEP titration strategy — higher PEEP does not mean titrating upward "
            "incrementally."
        ),
        keywords=["PEEP", "higher PEEP", "moderate-severe ARDS",
                  "positive end-expiratory pressure"],
    ),

    _c(
        chunk_id="ssc2026_s075_no_incremental_peep",
        content=(
            "For adults with sepsis and moderate-severe ARDS, using an incremental "
            "PEEP titration strategy is RECOMMENDED AGAINST."
        ),
        condition="sepsis",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Respiratory Support — statement 75",
        statement_number=75,
        recommendation_strength=RS.STRONG_AGAINST,
        certainty_of_evidence=CE.MODERATE,
        evidence_gap_note=(
            "STRONG recommendation AGAINST. Read together with statement 74, which "
            "suggests higher over lower PEEP: the guideline favours higher PEEP but "
            "opposes reaching it by incremental titration."
        ),
        keywords=["PEEP titration", "incremental", "recruitment manoeuvre",
                  "against", "ARDS"],
    ),

    _c(
        chunk_id="ssc2026_s077_nmba_boluses",
        content=(
            "For adults with sepsis and moderate-severe ARDS, intermittent "
            "neuromuscular blocking agent (NMBA) boluses are suggested over continuous "
            "NMBA infusion."
        ),
        condition="sepsis",
        chunk_type=ChunkType.DOSING_TABLE,
        applicable_setting=ApplicableSetting.INSIDE_ICU,
        source_section="Respiratory Support — statement 77",
        statement_number=77,
        recommendation_strength=RS.CONDITIONAL_FOR,
        certainty_of_evidence=CE.MODERATE,
        keywords=["NMBA", "neuromuscular blockade", "intermittent boluses",
                  "continuous infusion", "paralysis", "ARDS"],
    ),
]
