# Corrections log

Every material error found in this analysis and what it did to the numbers. Kept because
the size of the corrections is itself information about how much confidence the output
deserves. The largest early change was to an expression ratio.

The first twelve entries record the original audit. Numerical effects in those entries
refer to the model version at the time. For the current inputs, see the
[December 2026 audit](#december-13-2026-source-audit).

Roughly in order of magnitude.

---

## 1. RSEM vs nTPM

**The error.** Tumor WT1 was taken from TCGA RSEM values and normal-tissue WT1 from Human
Protein Atlas nTPM, then divided. Those are different normalizations from different
pipelines. The ratios were arithmetically valid and biologically meaningless.

**The fix.** Re-ran everything on **UCSC Xena TOIL**, which reprocesses TCGA and GTEx
through one pipeline, so tumor and normal are directly comparable.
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

**The error.** The TOIL pull filtered tumor samples on `Primary Tumor`. AML samples are
coded **`Primary Blood Derived Cancer - Peripheral Blood`**, so AML — the lead indication —
came back with **zero** tumor samples and silently fell out of the ranking.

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

**The fix.** Clinical stopping rules and tolerability beyond the trial remain uncertain. The REGAL protocol doses **until relapse**. The cap is a
**payer/economic** assumption about reimbursement duration, not a clinical one, and is now
labeled that way in both the code (`cap_years`) and the explorer UI.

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

## 6. The two REGAL "80"s

**The error.** An 80% figure was taken at face value from secondary commentary as a REGAL
efficacy result. This entry then over-corrected, and denied that any 80% response figure
existed. Both versions were wrong.

**The fix.** Two separate 80s exist. Neither is a clinical response rate.

- The **80th death** is the prespecified event trigger for the final OS analysis.
- **80% GPS-specific immune response**, in a blinded analysis of a randomly selected sample
  of GPS-treated patients, announced at the January 2025 interim analysis, against 64% in
  the Phase 2 CR2 study.

This entry previously stated that the 80 "is not a response rate and never was." That was
itself an error, corrected on 27 December 2026 after the interim release was re-read.

The immune-response figure carries no published denominator, assay or selection method
beyond "randomly selected." At a sample of ten, 8/10 gives a 95% Wilson interval of roughly
49-94%. The design paper classifies antigen-specific T-cell response as **exploratory**
(§2.2.3). Immunogenicity is not survival benefit.

Actual REGAL: n=126, median OS **24.0 vs 14.7 months**, HR **0.59**, p=0.035, final readout
**17 November 2026**.

The model's **user-set biomarker gate parameter**, defaulting to 0.80 at the user's explicit
request, remains an assumption about WT1 expression rather than a result. Reading the
immune-response rate as a percentile of the AML expression distribution would additionally
assume that the responders were the highest expressers, which no published analysis
establishes. Setting the parameter to anything else re-derives the WT1 percentile threshold
from the TOIL distribution. [Interim announcement](https://www.globenewswire.com/news-release/2025/01/23/3014244/0/en/SELLAS-Life-Sciences-Announces-Positive-Outcome-of-Interim-Analysis-for-its-Pivotal-Phase-3-REGAL-Trial-of-GPS-in-Acute-Myeloid-Leukemia.html) · [SEC exhibit](https://www.sec.gov/Archives/edgar/data/1390478/000110465925005648/tm254291d1_ex99-1.htm) · [Design paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC11760237/)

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

## 8. Tumor:normal reasoning stated backwards

**The error.** Normal-tissue WT1 expression was framed as a toxicity risk for expansion
indications.

**The fix.** REGAL reported predominantly mild to moderate treatment-related AEs.
Expression in normal tissues alone does not establish a safety concern, or a mechanism
of reduced efficacy. The verified RNA ratios are descriptive. Neither an antigen sink nor
a patient-level therapeutic window was measured.


---

## 9. HLA coverage saturated at 100%

Three independent bugs, each producing false near-total coverage:

- **Percentile rank is per-allele.** the 2% threshold applies to a reference distribution. Sweeping many windows can make
  allele-level hit counts saturate. Needs absolute affinity thresholds.
- **Sweeping all 2,399 alleles** lets the pan-allele predictor extrapolate onto thousands of
  rare variants. Panel restricted to alleles reaching ≥1% frequency somewhere: 124 alleles.
- **HLA-E and HLA-G** were in the frequency table. Non-classical, do not present to CD8.
  Excluded.

**Effect.** The strict single-peptide A/B analysis found 13 hits among 124 common alleles. Person-level coverage depends on the specified panel and population.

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

## 12. Reliability bound labeled backwards

In the CellGemma work that preceded the TAM model, within-compound prediction agreement was
labeled a reliability bound. This statistic describes repeat agreement. Inferring an
upper or lower bound on accuracy would require an error model and external observations.

---

## Correction attribution

Five of the twelve were caught by the user, including three of the five largest. Three came
from re-deriving a number that looked plausible (post-transplant RFS, the REGAL 80, the
coverage saturation). Two came from unit checks. That ratio is worth remembering when
reading the current output: it has been wrong repeatedly, in both directions, and there is
no reason to think this is the last correction.

Entry 6 is the standing illustration. One of those three re-derivations was itself wrong,
went unchallenged here for a month, and was corrected only when the user pushed back on it
a second time. A correction log is not evidence that the corrections are right.

## December 13, 2026 source audit

Entries 1–12 above describe earlier model versions. Their totals, ratio estimates and clinical interpretation are historical.

| Finding | Correction and default impact |
|---|---|
| Ovarian histology | A whole-ovary incidence denominator had been treated as serous. Apply epithelial, serous, advanced-stage and platinum response fractions in sequence. Including refreshed incidence and cap accounting, gross ovarian TAM moves from $5.06B to $2.65B. |
| Geography and overlapping rows | Rebuild five solid-tumor sites from country-level GLOBOCAN 2024 incidence. Deduct carcinosarcoma from the broad corpus-uteri proxy. Breast gross falls from $7.52B to $6.36B including cap accounting. |
| WT1 sample selection and units | Substring matching included 57 uterine carcinosarcomas in the 315-sample sarcoma group. The corrected default gate is 89/258 (34.50% vs 38.10%). Reversing the log transform before computing fold change also reveals a zero normal denominator for AML. The earlier finite 449× and 852× figures were ratios of shifted counts. |
| REGAL populations and timing | November 17 was the topline date. The result was sponsor-reported OS, and GPS remained investigational. The initial WT1 screening rule changed after the first 20 patients. Broad CR2 is an upper bound on the transplant-eligibility factor. At 50% the gross CR2 scenario is $373M. |
| Calendar boundaries | A one-year cap included a dose at the start of year two even though year-one price excluded that dose. All capped windows now exclude the end date. Removing caps retains the same ten-year horizon. |
| ALL | One minus cumulative relapse incidence included people who died without relapse. Fit the published PFS median and ten-year PFS landmark. Classify the combined row as partly occupied given the labeled blinatumomab MRD subset. |
| SLS009 | ASH 2026 abstract 5155 gives 4.8 months overall median survival at 30 mg IV twice weekly and 8.8 months in the TP53-mutated subgroup. The stub's 8.8 months matched the sponsor's July 2025 data cut, which reported 8.8 months for all patients at 30 mg twice weekly with a median of one prior line. The final data supersede it, so this is an update rather than an error. |

Source links, population definitions and unresolved inputs are in [DATA_SOURCES.md](DATA_SOURCES.md). At the same $175,000 price, 80% AML gate and 15% carve-out, gross TAM moves from $23.21B to $18.60B and modeled uncontested TAM from $5.97B to $5.12B.
