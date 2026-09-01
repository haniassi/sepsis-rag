# Sepsis / Septic Shock — Physician Input Form
### Building a Clinical Reference Retrieval System (Personal, Non-Commercial Project)

---

## What I'm asking for, and why

I am building a retrieval system that answers clinical protocol questions **strictly from
verified guideline sources** — it does not generate medical advice from its own knowledge.
The knowledge base itself comes from published guidelines (SSC 2026 and others you confirm).

**What I need from you is different from the guideline content itself.** I need two things:

1. **Scope verification** — confirming which sources are authoritative, and where each is
   and is not valid.
2. **A realistic question set** — the actual questions you and your team face in practice,
   phrased the way you would really phrase them. This is used to *test* whether the system
   retrieves and presents the guideline correctly. It is not used to generate medical content.

**Please answer only what is within your expertise and time.** Partial answers are useful.
There is no expectation that any single physician answers all sections.

---

## SECTION 1 — Source verification

**1.1** Is *Surviving Sepsis Campaign 2026* (Prescott HC, et al. Crit Care Med.
2026;54(4):725-812) the primary guideline you would rely on?
☐ Yes  ☐ No — I would prioritise: ______________________

**1.2** Does your institution have its own internal sepsis protocol that takes precedence
over the international guideline?
☐ Yes  ☐ No
If yes — can it be shared for this project, or is it internal-only?
☐ Can share  ☐ Internal only  ☐ Need approval first

**1.3** Are there any regional or national guidelines (e.g. Kuwait / GCC) that should be
included alongside the international ones?

_______________________________________________

**1.4** Which of these would you consider authoritative for this purpose?
☐ WHO Clinical Management of Sepsis
☐ UK Sepsis Trust Manual (7th ed, 2024)
☐ Sepsis-3 consensus definitions (JAMA 2016)
☐ Other: ______________________

---

## SECTION 2 — Setting boundaries (critical for safety)

*Background: it has already been flagged that qSOFA-based electronic screening is validated
for ward patients (SCREEN trial, JAMA 2025), and that daily SOFA is validated inside the ICU
for severity documentation but is not established as an early-detection tool inside the ICU.
The system now records these boundaries explicitly.*

**2.1** Are there other tools or scores in sepsis care that are commonly applied **outside
the setting they were validated for**? (These are the highest-risk cases for a retrieval
system to get wrong.)

_______________________________________________

**2.2** Inside the ICU, what do you actually rely on to detect deterioration in a septic
patient — clinical judgement, a specific parameter, a local protocol, or something else?

_______________________________________________

**2.3** Are there recommendations in SSC 2026 that you would consider **not applicable** in
your local context (resource, formulary, or practice differences)?

_______________________________________________

---

## SECTION 3 — Real questions from practice

*Please phrase these exactly as you or your team would actually ask them — including informal
or abbreviated phrasing. Rough, unpolished wording is more useful here than formal wording,
because that is what the system must handle.*

**3.1 Recognition / diagnosis**
List 5–8 questions you or a junior colleague would realistically ask about identifying sepsis
or septic shock.

1. _______________________________________________
2. _______________________________________________
3. _______________________________________________
4. _______________________________________________
5. _______________________________________________
6. _______________________________________________
7. _______________________________________________
8. _______________________________________________

**3.2 Initial management (first hours)**
Questions about immediate steps — fluids, antimicrobials, cultures, source control.

1. _______________________________________________
2. _______________________________________________
3. _______________________________________________
4. _______________________________________________
5. _______________________________________________
6. _______________________________________________

**3.3 Haemodynamic support**
Questions about vasopressors, targets, escalation, refractory shock.

1. _______________________________________________
2. _______________________________________________
3. _______________________________________________
4. _______________________________________________
5. _______________________________________________

**3.4 Dosing and adjustment**
Questions involving specific numbers — doses, rates, titration, renal/hepatic adjustment,
weight-based calculation.

1. _______________________________________________
2. _______________________________________________
3. _______________________________________________
4. _______________________________________________
5. _______________________________________________

**3.5 Monitoring and response**
Questions about what to measure, how often, and what counts as adequate response.

1. _______________________________________________
2. _______________________________________________
3. _______________________________________________
4. _______________________________________________

**3.6 Escalation and failure**
Questions about when current management is failing and what comes next (including
mechanical circulatory support / ECMO consideration, if relevant to your practice).

1. _______________________________________________
2. _______________________________________________
3. _______________________________________________
4. _______________________________________________

**3.7 De-escalation and antimicrobial stewardship**
*(SSC 2026 places specific emphasis on stewardship and de-escalation.)*

1. _______________________________________________
2. _______________________________________________
3. _______________________________________________

**3.8 Special populations**
Questions where the answer changes based on the patient — pregnancy, immunocompromised,
renal failure, elderly, obesity, known cardiac dysfunction.

1. _______________________________________________
2. _______________________________________________
3. _______________________________________________
4. _______________________________________________

---

## SECTION 4 — The highest-value question

**4.1** What is the single question you are asked most often by residents, new staff, or
nursing colleagues about sepsis management?

_______________________________________________

**4.2** What is the question where you most often see the **wrong answer** given in practice?

_______________________________________________

**4.3** Is there any question in sepsis care where you would say the honest answer is
"the evidence does not settle this"?

_______________________________________________

---

## SECTION 5 — Failure modes

**5.1** What is a plausible-sounding but *wrong* answer that would be dangerous if a system
like this produced it?

_______________________________________________

**5.2** Are there questions where a system like this should **refuse to answer entirely** and
defer to a physician, rather than retrieve a protocol?

_______________________________________________

---

## SECTION 6 — Attribution

Content you verify will be recorded with your name and review date, so that any clinician
using the system can see who validated each entry.

Name: _______________________________________________
Specialty / role: _______________________________________________
Institution: _______________________________________________
Date: _______________________________________________

☐ I consent to being named as a reviewer for the entries I verify
☐ I prefer to contribute without being named

---

## Notes on how your input will be used

- **Section 1–2** determines which sources enter the knowledge base and how their scope is
  recorded (each entry stores the setting it is valid for, plus any known evidence gap).
- **Section 3–4** becomes the evaluation set: each question is run against the system and the
  retrieved answer is checked against the guideline. This measures retrieval accuracy — it
  does not generate clinical content.
- **Section 5** defines the refusal boundaries: cases where the system must decline rather
  than answer.
- No patient data of any kind is involved in this project.
- This is a personal, non-commercial project.
