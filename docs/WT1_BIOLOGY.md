# WT1 as a target: pan-cancer expression and the therapeutic window

Scripts and outputs: [`analysis/wt1/`](../analysis/wt1/)

## The question

SELLAS states GPS has potential in "20+ hematologic and solid tumor cancers". The deck
gives no list and no incidence figures. This is the check.

## Pan-cancer expression triage

`analysis/wt1/fetch_tcga.py` pulls WT1 across all 32 TCGA PanCancer Atlas cohorts via the
cBioPortal API: 10,071 tumours. `analysis/wt1/analyse.py` ranks them against the AML
median, AML being the indication where GPS has Phase 3 data.

![Pan-cancer triage](figures/wt1_pancancer_triage.png)

**Only three cohorts have a median WT1 at or above AML's**: ovarian serous (4,895 RSEM),
mesothelioma (1,606) and AML itself (185). The fourth-ranked disease, uterine
carcinosarcoma at 92, is already below the bar, and it falls off a cliff from there.
Melanoma is 2.6, glioblastoma 1.8, head and neck 0.7.

So at the level that matters, the list is about three diseases rather than twenty.
"WT1-expressing" at detectable-by-IHC is a much lower bar, and that is the bar the 20+
figure counts against.

Several cancers have an unremarkable median but a long right tail, meaning a WT1-high
subpopulation exists: sarcoma (median 16, p90 898), kidney clear cell (18 / 245), breast
(12 / 178, with p95 464 and p99 1,976).

### One contradiction worth knowing

The Human Protein Atlas antibody data reports WT1 protein positivity in melanoma and
glioma. TCGA RNA puts melanoma at 2.6 and glioma at 0.3-1.8, near the floor. Those do not
reconcile, and the likely explanation is non-specific antibody binding rather than real
protein. If melanoma or glioma appears in WT1 target literature, that IHC result is
probably where it traces back.

## The therapeutic window, and a correction

Expression alone is not the question. What matters is the gap between tumour and the
patient's own normal tissue, because a T cell cannot distinguish them if both present the
same peptide at similar density.

**An earlier version of this analysis compared TCGA RSEM against Human Protein Atlas
nTPM.** Different pipelines, different normalisation, so the absolute ratios were
meaningless. `analysis/wt1/toil_wt1.py` and `toil_ratios.py` fix this by pulling both
sides from UCSC Xena's TOIL dataset, where TCGA tumours and GTEx normals are reprocessed
identically: 9,358 primary tumours against 7,851 normals.

The fix overturned several conclusions.

| Indication | Normal tissue | Tumour:normal, median | Selected subset |
|---|---|---:|---:|
| AML | whole blood | **449x** | **852x** |
| Breast | breast | 10.4x | **464x** |
| Soft tissue sarcoma | adipose | 14.4x | **429x** |
| Pancreatic | pancreas | 8.1x | 76x |
| Ovarian serous | ovary | **3.1x** | 3.1x |
| Mesothelioma | — | no GTEx comparator | — |
| Kidney clear cell | kidney | **0.05x** | 0.84x |
| Uterine carcinosarcoma | uterus | **0.04x** | 0.16x |
| Endometrial | uterus | **0.03x** | 0.28x |
| Testicular | testis | 0.03x | 0.29x |

**Ovarian collapsed from an apparent ~175x to 3.1x.** Normal ovary is genuinely WT1-high,
and because 98% of ovarian tumours already clear the gate, selection adds nothing. The
largest line in the TAM has almost no therapeutic window on this measure.

**Four indications came out below 1x** — the tumour expresses *less* WT1 than its own
normal tissue of origin. Endometrial, uterine carcinosarcoma, renal clear cell and
testicular are not weak WT1 targets, they are backwards ones.

**Sarcoma reversed upward**, from an apparent 1.1x to 14.4x at median and 429x selected.
The earlier figure was an artifact.

Units still differ in interpretation (log2 norm-count), but a constant pipeline factor
cancels when ratios are compared to each other, so the **ordering** is sound.

## Normal tissue is the tolerance constraint

`analysis/wt1/normals.py`, from the Human Protein Atlas consensus data (nTPM):

| | |
|---|---|
| fallopian tube | 49.2 |
| endometrium | 41.8 |
| ovary | 27.9 |
| testis | 18.2 |
| adipose (mesothelial cells) | 14.9 |
| spleen | 10.9 |
| kidney | 9.7 |
| **bone marrow** | **0.0** |
| breast | 0.0 |

This is why AML was the right lead indication, and it is not because AML has the most WT1.
AML's median is 26x *lower* than ovarian. What AML has is a near-zero normal baseline in
the compartment where the killing has to happen.

### Two things this does and does not mean

It does **not** mean on-target toxicity. REGAL patients have fallopian tubes, endometrium,
ovaries and kidneys expressing WT1, were vaccinated against it, and the worst that
happened was grade 1 injection-site reactions. Four trials show no autoimmune attack. The
toxicity argument is answered by data.

What it does mean is narrower. Systemic tolerance is a property of the patient, not the
tumour, so it does not differentiate indications. What differs is the **local compartment**
where cytotoxicity has to occur: in AML that is marrow with no WT1, in gynaecological
cancers it is tissue that is itself among the highest WT1 expressers in the body. That
creates an antigen sink and local tolerogenic pressure exactly where you need killing. The
failure mode is a blunted response, not toxicity, which is why a clean safety record does
not speak to it.

And in ovarian and endometrial maintenance specifically, surgery has usually already
removed the uterus, ovaries and tubes, so the WT1-positive tissue is physically gone. What
survives the counter-argument is that WT1 is a **lineage** antigen in those diseases
rather than a tumour-specific one, which weakens the case for choosing it over another
target.

## Cancers absent from the triage

TCGA PanCancer Atlas has no cohort for: multiple myeloma, MDS, ALL, CML, CLL,
myelofibrosis, Wilms tumour, desmoplastic small round cell tumour, Ewing sarcoma,
rhabdomyosarcoma, neuroblastoma, peritoneal mesothelioma or small cell lung cancer. TCGA
SARC is adult soft-tissue only.

Resolved since:

- **MDS**: pooled WT1 overexpression 66.70% (95% CI 52.5-80.9), essentially identical to
  AML's 66.31% by the same 2026 meta-analysis of 66 studies and 14,383 patients. Added.
- **ALL**: 73.95% (95% CI 66.7-81.2), the highest of the haematological malignancies.
  Added.
- **Multiple myeloma**: **negative**. WT1 is reported lower in myeloma than in acute
  leukaemia (Azuma 2004, Hatta 2005 n=17) and normal in peripheral blood in all 50
  patients of Saatci 2010, whose authors concluded it is not a useful marker. The MSK
  post-ASCT dendritic-cell vaccine used WT1 as one of three antigens, so it is not
  load-bearing there either. Not added.
- **Wilms tumour**: the gene's namesake, but ~90% cure rates leave no room for maintenance
  and paediatric development is slow.
- **DSRCT**: driven by an EWSR1-WT1 fusion, making it the purest WT1 target in oncology
  and commercially negligible.
