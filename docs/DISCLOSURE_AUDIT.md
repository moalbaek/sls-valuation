# Disclosure audit

What SELLAS says in public materials, checked against primary sources. Included because
several claims in the TAM model's favor do not survive the check, and a model built only
on the company's own framing would be worth less than nothing.

## 1. "WT1 is not expressed in adult tissues"

**Material misstatement.**

Variants of this appear across investor materials. The primary data contradict it directly.
Human Protein Atlas consensus nTPM and GTEx both show substantial constitutive WT1 in:

| Tissue | Level |
|---|---|
| Ovary | high |
| Testis | high |
| Kidney (podocytes) | moderate-high |
| Mesothelium (pleura, peritoneum) | moderate |
| Spleen | moderate |
| Bone marrow (CD34+ progenitors) | low-moderate |

This is textbook WT1 biology, not an obscure finding: WT1 is named for Wilms tumor, a
paediatric kidney cancer, because of its role in nephron development, and germline WT1 loss
causes Denys-Drash and Frasier syndromes with renal and gonadal phenotypes.

**What it does and does not imply.** It does *not* imply GPS is unsafe. REGAL patients have
kidneys, mesothelium and marrow, and the AE profile was benign. Central tolerance to a
self-antigen is the likely reason, and it cuts both ways — it is also the main reason the
immune response may be weaker than the deck implies.

What it *does* imply is a **local antigen sink**: in tumors sitting next to a
WT1-expressing normal compartment (mesothelioma against pleura, ovarian against ovary and
peritoneum), the ratio the model actually cares about is tumor:adjacent-normal, not
tumor:blood. That is why the model applies a per-indication differential rather than
treating all WT1-positive tumors as equivalent. See [WT1_BIOLOGY.md](WT1_BIOLOGY.md).

A company stating the opposite of a well-documented expression pattern is a governance
signal independent of the science.

## 2. "GPS covers ~90% of HLA types"

**Unsupported as stated.** The independent binding work in
[HLA_COVERAGE.md](HLA_COVERAGE.md) puts predicted class I coverage at **45-57%** across
ancestries, reaching ~99% only if HLA-C is included — which is not defensible given thin
HLA-C training data and roughly 10x lower HLA-C surface expression.

Class II coverage is plausibly broader (DR binding is promiscuous, and two of the four
peptides are native long peptides), so a combined figure above 57% is not impossible. But
no public SELLAS document shows the calculation, the allele panel, or the threshold, and
~90% cannot be reproduced from the peptide sequences.

## 3. "20+ WT1-expressing cancers"

**Unsupported as a claim about addressable indications.** True in the trivial sense that
more than 20 tumor types show detectable WT1 mRNA. Not true in the sense the deck implies.

Re-running the pan-cancer comparison on Xena TOIL (one pipeline for TCGA and GTEx, so the
units are actually comparable) gives **four indications below 1x tumor:normal** — the
tumor expresses *less* WT1 than the matched normal tissue. See
[CORRECTIONS.md](CORRECTIONS.md#1-rsem-vs-ntpm).

The model carries 12 indications, not 20+, and five of those are low-confidence.

## 4. REGAL enrolled transplant-ineligible patients only

**Not a misstatement, but routinely omitted.** ClinicalTrials.gov NCT04229979 inclusion
criterion 6 restricts enrolment to patients **not eligible for allogeneic transplant**.

This matters for the model in both directions:

- The largest single line in a naive TAM build is post-transplant AML maintenance. REGAL
  says nothing about it. Transplanted patients have a donor immune system, graft-versus-
  leukaemia effect, and ongoing immunosuppression. Whether a WT1 vaccine adds anything on
  top is an open question, and the model marks post-transplant lines as inference.
- Conversely, the REGAL population is relatively unfit, which arguably understates what
  GPS could do in fitter patients.

The model therefore reports **"REGAL setting alone"** as a separate scenario line
(~$0.75B) so the gap between what is evidenced and what is extrapolated is visible rather
than buried.

## 5. Immune-response endpoint

The investor deck references immune response as a trial endpoint. It does **not** appear in
the ClinicalTrials.gov NCT04229979 secondary outcome measures. It may be exploratory, or
collected under a separate correlative protocol. Either is normal; the asymmetry between
the registry and the deck is the point.

## 6. Post-transplant HLA class II downregulation

Not a SELLAS claim, and not disclosed by SELLAS either. Independent literature reports
**30-50% HLA class II downregulation at post-transplant AML relapse**. GPS's reported
immune responses are CD4-dominant, and CD4 responses require class II. If the
post-transplant indication is the growth story, this is a mechanism-level risk that belongs
in the risk factors and is not there.

## Two questions worth putting to IR

1. **Publish OS or immune response broken out by HLA type.** If the REGAL benefit is
   concentrated in A\*02:01 carriers, the addressable population is roughly half what the
   model assumes and the expansion thesis changes shape. If it is flat across HLA, that is
   the single strongest piece of evidence for the broad-coverage claim, and it already
   exists in the trial data.
2. **What is the basis for the ~90% HLA coverage figure** — which alleles, which threshold,
   class I only or class I plus class II?

## Scope and status

**The author is long SLS in shares.** This page criticises the disclosures of a company
he owns, which cuts against his own position rather than for it, but the interest is
disclosed either way. See the [README](../README.md) for the full statement.

This file was written by Claude (Anthropic) as part of the work described in the
[README](../README.md), whose warning applies in full here and matters more on this
page than anywhere else in the repository.

This is an outside reconstruction from public sources as of December 2026. It is not an
allegation of securities fraud and no determination of materiality under securities law is
intended or implied. Claims may have been updated or corrected in materials published after
the dates checked. Verify against current filings before relying on any of it.
