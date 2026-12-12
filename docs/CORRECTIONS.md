# Corrections log

Every material error found in this analysis and what it did to the numbers. Kept because
the size of the corrections is itself information about how much confidence the output
deserves — the largest single fix moved one indication by 56x.

Roughly in order of magnitude.

---

## 1. RSEM vs nTPM

**The error.** Tumour WT1 was taken from TCGA RSEM values and normal-tissue WT1 from Human
Protein Atlas nTPM, then divided. Those are different normalisations from different
pipelines. The ratios were arithmetically valid and biologically meaningless.

**The fix.** Re-ran everything on **UCSC Xena TOIL**, which reprocesses TCGA and GTEx
through one pipeline, so tumour and normal are directly comparable.
`analysis/wt1/toil_ratios.py`.

**Effect.** This was the single largest correction in the project.

| Indication | Before | After |
|---|---|---|
| Ovarian | ~175x | **3.1x** |
| Sarcoma | 1.1x | **14.4x** |
| (four indications) | >1x | **below 1x** |

Ovarian went from the headline opportunity to a marginal one. Sarcoma went the other way.
Four indications turned out to express *less* WT1 than their matched normal tissue and were
dropped or demoted. Anyone repeating this analysis from TCGA plus HPA will get the same
wrong answer.

---

## 2. AML sample-type filter

**The error.** The TOIL pull filtered tumour samples on `Primary Tumor`. AML samples are
coded **`Primary Blood Derived Cancer - Peripheral Blood`**, so AML — the lead indication —
came back with **zero** tumour samples and silently fell out of the ranking.

**The fix.** Explicit sample-type allowlist per indication.

A related trap in the same pull: Xena phenotype fields return integer codes, not strings.
Decoding requires `xena.field_codes`. Without it the filter matches nothing and returns an
empty frame rather than an error.

---

## 3. Breast cancer omitted

**The error.** Breast was simply left off the candidate list. No reasoning, just an
inconsistency — it meets the same WT1 and low-disease-burden criteria as several
indications that were included.

**The fix.** Added. At default assumptions it is the **second-largest line in the model at
$5.89B**, so the omission was worth roughly a quarter of the headline.

Flagged by the user, not by me. Prompted the omission sweep that produced
[METHODOLOGY.md](METHODOLOGY.md)'s inclusion criteria, so that candidate selection is a
stated rule rather than a judgement call.

---

## 4. Dose cap: clinical vs economic

**The error.** The model capped dosing at a fixed number of years and implicitly justified
it as a clinical limit.

**The fix.** There is no clinical reason to stop dosing a vaccine with a benign AE profile
in a patient still in remission. The REGAL protocol doses **until relapse**. The cap is a
**payer/economic** assumption about reimbursement duration, not a clinical one, and is now
labelled that way in both the code (`cap_years`) and the explorer UI.

**Effect.** The uncapped scenario is **+$7.1B** ($30.2B headline vs $23.2B). Reported as a
toggle, not folded into the default, because the payer constraint is real even though the
clinical one is not.

---

## 5. Treatment duration not modelled

**The error.** Revenue per patient was a flat figure that ignored how long patients stay on
drug. Since GPS doses until relapse, duration is a function of RFS, which varies by
indication by a factor of several.

**The fix.** Survival-weighted dose counting. `src/slsval/duration.py` implements
exponential and cure-fraction survival; `expected_doses()` integrates the actual REGAL dose
schedule against it.

**Effect.** Only **+16%**, which was less than expected. The reason is that the REGAL
schedule tapers hard — 14 doses in year one, then 6, then 4 — so doubling median RFS
nowhere near doubles revenue. Worth knowing before assuming long-RFS indications are
proportionally more valuable.

---

## 6. "80% of REGAL patients responded"

**The error.** Taken at face value from secondary commentary.

**The fix.** The 80 is the **prespecified 80th death**, the event trigger for the final OS
analysis. It is not a response rate and never was.

Actual REGAL: n=126, median OS **24.0 vs 14.7 months**, HR **0.59**, p=0.035, final readout
**18 November 2026**.

The 80% figure survives in the model only as a **user-set biomarker gate parameter**
defaulting to 0.80, at the user's explicit request, and is labelled as an assumption rather
than a result. Setting it to anything else re-derives the WT1 percentile threshold from the
TOIL distribution.

---

## 7. Adverse-event advantage not modelled

**The error.** GPS's benign AE profile was discussed but never entered the numbers, despite
being the main competitive differentiator against venetoclax and azacitidine in a
maintenance setting.

**The fix.** A **15% intolerance carve-out**: the share of the addressable population that
cannot stay on current SOC maintenance and is therefore reachable by a tolerable
alternative regardless of comparative efficacy.

Flagged by the user.

---

## 8. Tumour:normal reasoning stated backwards

**The error.** Normal-tissue WT1 expression was framed as a toxicity risk for expansion
indications.

**The fix.** The user's objection was decisive: *REGAL patients have that tissue too and
had no AEs.* Systemic tolerance to a self-antigen is a property of the **patient**, not of
the tumour, so it does not vary by indication and cannot be an expansion-specific risk.

What *does* vary by indication is the **local antigen sink** — a tumour adjacent to a
WT1-expressing normal compartment competes with it for T-cell attention. Mesothelioma
against pleura and ovarian against ovary/peritoneum are the cases that matter. Rewritten as
a per-indication differential.

---

## 9. HLA coverage saturated at 100%

Three independent bugs, each producing false near-total coverage:

- **Percentile rank is per-allele.** ~2% of any peptide set passes a 2% threshold for every
  allele, making "allele is hit" near-tautological. Needs absolute affinity thresholds.
- **Sweeping all 2,399 alleles** lets the pan-allele predictor extrapolate onto thousands of
  rare variants. Panel restricted to alleles reaching ≥1% frequency somewhere: 124 alleles.
- **HLA-E and HLA-G** were in the frequency table. Non-classical, do not present to CD8.
  Excluded.

**Effect.** 2390/2399 alleles "hit" → **13 of 124**. Coverage 100% → **45-57%**.

---

## 10. Post-transplant AML RFS was impossible

**The error.** Median RFS of 18 months assumed for post-transplant AML maintenance.

**The fix.** Published 2-year leukaemia-free survival post-transplant is ~55%, which
requires a median **above** 24 months. 18 is arithmetically inconsistent with it. Corrected
to **28 months**.

MDS remains **unresolved** — the literature reports a 5-80% range depending on IPSS-R
stratification and conditioning intensity, and no single defensible figure emerged. Marked
low-confidence in the data file rather than given a false point estimate.

ALL is in the model but mechanistically poor: **79% of ALL relapses occur within 12
months**, which is faster than a vaccine plausibly generates a response.

---

## 11. Multiple myeloma assessed and rejected

Not an error in the published model — recorded so the negative result is not re-derived.
Myeloma was evaluated as a candidate indication and came out **negative**. Do not add it.

---

## 12. Reliability bound labelled backwards

In the CellGemma work that preceded the TAM model, within-compound prediction agreement was
labelled a reliability **floor**. It is a **ceiling** — agreement between two predictions of
the same perturbation bounds how well the model could possibly do on different ones.
Renamed.

---

## Correction attribution

Five of the twelve were caught by the user, including three of the five largest. Three came
from re-deriving a number that looked plausible (post-transplant RFS, the REGAL 80, the
coverage saturation). Two came from unit checks. That ratio is worth remembering when
reading the current output: it has been wrong repeatedly, in both directions, and there is
no reason to think this is the last correction.
