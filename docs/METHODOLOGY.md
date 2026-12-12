# Methodology

How every number in the model is derived, in the order the engine computes them.

## 1. Incidence

US and EU5 annual incidence per indication, held in `data/indications/gps.yaml`.

AML is the best-sourced: 21,000 US and 16,000 EU5, from the SELLAS corporate deck citing
GlobalData. The rest are standard published epidemiology and have not been individually
re-verified. Uterine carcinosarcoma was derived from an age-adjusted rate of 1.36 per
100,000 women (USCS 2017) applied to the US female population.

## 2. Share reaching the low-disease-burden setting

The setting matters more than the disease. GPS is not for active advanced cancer: REGAL
treated patients already in remission, to stop recurrence. Therapeutic cancer vaccines
have a consistent record of failing against bulky disease because they need months to
build a response and the tumour does not wait. So every candidate indication had to be
checked for whether an analogous low-burden setting exists at all.

| Indication | Share | Basis |
|---|---|---|
| AML CR2 | 13.5% | Kurosawa 2010 via the SELLAS deck: CR2 is 12-15% of AML |
| AML post-transplant | 18% | estimate from the same funnel |
| AML CR1 | 30% | CR1 is 50-55%; non-transplant maintenance-eligible is a subset |
| Ovarian | 56% | ~75% present advanced x ~75% achieving CR/PR to platinum |
| Mesothelioma | 13% | ~15% reach surgery x 85% achieving macroscopic complete resection |
| MDS post-transplant | 12% | estimate, not separately sourced |
| ALL post-transplant | 15% | estimate, not separately sourced |
| Uterine carcinosarcoma | 50% | stage I-II share |
| Endometrial | 20% | high-risk share |
| Sarcoma | 60% | resectable share |
| Breast | 25% | high relapse risk share |
| Renal | 17% | high-risk M0 plus resected M1, per the KEYNOTE-564 population |

The mesothelioma 15% surgical rate and the MDS 12% transplant rate are the weakest inputs
in the whole model. Both lines are small, so the error does not propagate far.

## 3. The biomarker gate

REGAL enrolled **without** selecting on WT1. That is the fact the gate is built on.

If a fraction R of unselected AML CR2 patients benefit, then the WT1 level at which GPS
works is the (100−R)th percentile of the AML distribution. Set the gate there and ask what
share of every other indication's tumours clear it.

At R = 80% the gate is the 20th percentile of AML, log2 6.87 on the TOIL scale.

`data/reference/wt1_gate_lookup.csv` tabulates this for R from 40% to 99%, computed from
9,358 TCGA primary tumours on the UCSC Xena TOIL pipeline. **The self-consistency check is
that AML's own share comes back equal to R**, which `test_gate_is_self_consistent_in_the_reference_indication`
enforces to within 1.2 percentage points.

MDS and ALL are not in TCGA. They are bridged off AML using pooled WT1 overexpression
prevalence from a 2026 meta-analysis of 66 studies and 14,383 patients: AML 66.31%,
MDS 66.70%, ALL 73.95%. So MDS tracks AML almost exactly and ALL sits about 12% above it.

**R is an assumption.** REGAL has not published a responder or immune-response rate, and
as the disclosure audit notes, the immune-response endpoint appears in the SELLAS deck but
not in the ClinicalTrials.gov secondary outcomes. The nearest published anchor is the
phase 2 AML trial's 9 of 14 tested patients (64%) with an immune response in at least one
assay.

### The gate is not the only filter

The gate asks whether there is enough WT1 in **absolute** terms. It does not ask whether
there is enough **relative to the patient's own normal tissue**. Those diverge at
permissive settings: at R = 80%, half of endometrial tumours clear the absolute gate while
still expressing less WT1 than normal endometrium. See [WT1_BIOLOGY.md](WT1_BIOLOGY.md).

## 4. Revenue per patient

Not an annual price. The REGAL protocol doses **until relapse**, and the schedule tapers
steeply: 14 doses in year one, 6 in year two, then 4 a year. Price per dose is the $175k
year-one anchor divided by the 14 year-one doses, so $12,500.

Expected doses sum the schedule weighted by the probability of still being on therapy.
Two survival shapes:

**Exponential** — constant hazard, everyone eventually relapses. Fine for AML CR2.

**Cure fraction** — a share never relapses and the hazard plateaus. This is the real shape
after allogeneic transplant and in adjuvant solid tumours. An exponential fitted to a
landmark understates long-run dosing badly here because it keeps declining while reality
flattens. For post-transplant AML the two models agree within 2% when capped at 3 years
and diverge to $242,625 versus $436,475 when uncapped.

### Treatment caps

The cap is **economic, not clinical**, and the model labels it that way.

The caps on the comparators exist largely because of cumulative toxicity: abemaciclib 2
years in monarchE, pembrolizumab 17 cycles in KEYNOTE-564, niraparib 3 years in PRIMA.
That reason does not transfer to GPS, whose toxicity is grade 1/2 injection-site reactions
and whose own protocol is uncapped. What replaces it is payer pressure: at $12,500 a dose
and 4 doses a year, indefinite GPS runs about $50k a year forever, and in adjuvant breast
roughly 80% of high-risk patients never relapse.

Removing caps everywhere takes headline TAM from $23.2B to $30.2B. The entire difference
sits in four adjuvant solid rows, because the haematology settings are already uncapped.

The net effect of per-indication duration is small: revenue per patient spans only
$169,653 to $233,382 across twelve indications, because short-RFS-uncapped and
long-RFS-capped settings land in the same place.

## 5. Antigen-escape discount

For a vaccine, loss of antigen presentation is close to a kill switch.

Pan-cancer genetic immune escape runs 24-26% and HLA-I loss of heterozygosity alone 17-18%
(Nature Genetics 2023, LILAC, 6,319 samples). The model applies **25% to solid tumours**,
using the broader genetic-immune-escape figure rather than LOH alone, because B2M and
antigen-presentation machinery defects block presentation just as effectively.

Exceptions: **renal 50%**, because kidney shows the highest escape rates in that study
(chromophobe 74%, almost entirely HLA-I LOH); **AML CR1 and CR2 10%**, because
haematological malignancies in remission are a different setting, though note that ovarian
and AML were both excluded from HLA typing in the TCGA-based work for insufficient class I
coverage, so those two discounts are assumptions rather than measurements.

Post-transplant settings take 25%, driven by HLA loss at relapse running 23% after
haploidentical, 12% after mismatched unrelated and 4% after matched unrelated transplant.
A sharper concern there: **HLA class II downregulation occurs in 30-50% of post-transplant
AML relapses**, and GPS's responders are predominantly CD4, which is class II restricted.

Those rates are measured **at relapse**, so they are escape mechanisms already selected for
by donor T-cell pressure. A vaccine given in remission acts before that selection, which
argues the discount is too harsh. But vaccine pressure may itself select for that escape,
which argues it is self-fulfilling.

## 6. Competitive carve-out

Competition is a four-level enum: open, partly occupied, occupied, crowded.

Open settings keep their full post-escape value. The rest keep only the share of patients
who **cannot tolerate the incumbent** and are therefore uncontested rather than
competitive. Default 15%.

This is modelled as a carve-out rather than a vague share uplift because the argument is
specific: maintenance patients are in remission and feel well, and the incumbents are
myelosuppressive or otherwise hard to take, while GPS is not. The 15% is an estimate, not
a sourced discontinuation rate, and is the weakest assumption in the model. Real
discontinuation-for-toxicity rates exist for Onureg, the PARP inhibitors, abemaciclib and
adjuvant pembrolizumab, and replacing the blanket figure with per-row rates is the obvious
next improvement.

Note that the clean safety record is for GPS as **monotherapy**. The ovarian and
mesothelioma programmes run GPS with a checkpoint inhibitor and that profile does not
transfer.

## 7. What is deliberately absent

No probability of success. No time discounting. No launch timing. No peak share. No
pricing erosion. No exclusivity modelling. Converting this into an rNPV is the next layer
and is not attempted here.
