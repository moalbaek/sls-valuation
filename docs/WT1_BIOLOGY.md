# WT1 expression across tumor cohorts

The [TCGA PanCancer Atlas snapshot](../analysis/wt1/wt1_pancancer_ranking.csv) ranks ovarian serous and mesothelioma above the AML median (approximately 4,895, 1,606 and 185 RSEM respectively). Breast and sarcoma have smaller high-expression subsets. AML's median is a reference point chosen for this analysis. No trial has established it as the minimum level for GPS benefit.

![Pan-cancer triage](figures/wt1_pancancer_triage.png)

## Same-pipeline tumor and normal tissue

The Toil pull yields 9,358 TCGA primary tumor samples and 7,851 GTEx normals. Matching a normal tissue to a tumor is an analytical choice. Whole blood, adipose, and whole uterus, for example, have different cell compositions from their tumor comparators. These are independent group medians. TCGA adjacent-normal counts are also shown in the [reference table](../data/reference/wt1_tumor_normal.csv).

| Tumor | Reference | Primary tumor samples | Tumor/normal median | Selected subset/normal |
|---|---|---:|---:|---:|
| AML | Whole blood | 173 | Undefined | Undefined |
| Ovarian serous | Ovary | 419 | 3.05 | 3.07 |
| Mesothelioma | No matched GTEx tissue | 87 | — | — |
| Endometrial | Uterus | 180 | 0.025 | 0.28 |
| Uterine carcinosarcoma | Uterus | 57 | 0.039 | 0.16 |
| Soft tissue sarcoma | Adipose | 258 | 12.0 | 704 |
| Breast | Breast | 1,092 | 17.8 | 829 |
| Clear cell kidney | Kidney | 530 | 0.044 | 0.84 |
| Pancreatic | Pancreas | 178 | 9.09 | 88.6 |
| Testicular | Testis | 148 | 0.033 | 0.29 |

For each sample the analysis recovers normalized count as 2^x − 1. It divides the median tumor count by the median normal count. Median whole-blood expression is zero, so a finite AML fold change cannot be calculated. The selected column always uses the **AML median** (log2 8.811), even when the explorer uses its default 20th-percentile threshold (6.873). At the latter threshold 89 of 258 sarcoma samples qualify (34.50%). The 57 uterine carcinosarcomas belong to their own cohort. [Dataset metadata](https://toil.xenahubs.net/download/TcgaTargetGtex_RSEM_Hugo_norm_count.json) · [Analysis scripts](../analysis/wt1/)

None of these ratios enters the TAM formula. Cross-tissue bulk RNA can help prioritize hypotheses, but it does not measure malignant-cell peptide presentation, local immune tolerance, safety or clinical response. HPA reports WT1 in normal adult tissues. A low average in a tissue does not exclude expression in a small cell population, and discordance between RNA and staining does not establish antibody nonspecificity. REGAL's predominantly grade 1/2 treatment-related AEs provide clinical context in its studied population. [HPA](https://v24.proteinatlas.org/ENSG00000184937-WT1/tissue) · [REGAL result](https://www.sec.gov/Archives/edgar/data/1390478/000110465926128825/tm2629947d1_ex99-1.htm)

## Coverage outside TCGA

MDS and ALL use an indirect bridge from pooled WT1 **expression** prevalence, with wide intervals and heterogeneous assays. The reference cohorts are unselected by this model for disease stage. The other diseases outside the TCGA panel have no TAM here. Absence from the panel is a data limitation. [Meta-analysis](https://doi.org/10.1186/s40001-026-04421-w)
