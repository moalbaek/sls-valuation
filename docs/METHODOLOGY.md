# Methodology

## What the unit represents

For each setting, multiply annual new cases by the share reaching the setting, any additional eligibility restriction, the share above the hypothetical WT1 gate, and expected gross revenue per course. One year's incident entries are valued over their treatment courses. The result can also be interpreted as annual gross sales at theoretical steady state with constant inflow, duration, price and 100% uptake. It takes multiple years to reach that state. AML patients can enter multiple successive settings. The portfolio count therefore measures **setting entries**, with possible repeat individuals and uncertain feasibility of repeat GPS treatment.

## Incidence and eligibility

The [input audit](DATA_SOURCES.md) gives geography, year, site, histology conversions and source limitations. The YAML records each scenario fraction. The adult AML base uses legacy sponsor forecasts. The breast, ovarian, uterine, kidney and mesothelioma rows use comparable GLOBOCAN 2024 incidence estimates across regions.

The CR2 funnel starts with 37,000 adult AML cases × 13.5% = 4,995 entries. The trial required inability to undergo allo-SCT at enrollment, including patient preference or lack of a suitable donor. Prior transplant was possible under specified conditions. The 13.5% estimate covers CR2 generally. Set **% of CR2 patients in expected REGAL label** in the CR2 row's inputs in the explorer, or use `--cr2-eligible-share` in the CLI. At unchanged assumptions for the other inputs:

| % of CR2 patients in expected REGAL label | Entries before WT1 gate | Gross CR2 TAM | After 10% escape assumption |
|---:|---:|---:|---:|
| 25% | 1,249 | $187M | $168M |
| 50% | 2,498 | $373M | $336M |
| 75% | 3,746 | $560M | $504M |
| 100% (default upper bound on this factor) | 4,995 | $746M | $671M |

The scenarios also omit other trial screens, including age/fitness, therapy history and time from remission. No regulator has established a commercial GPS label in these sources. [Trial design and eligibility](https://pmc.ncbi.nlm.nih.gov/articles/PMC11760237/) · [REGAL result and regulatory plans](https://www.sec.gov/Archives/edgar/data/1390478/000110465926128825/tm2629947d1_ex99-1.htm)

## WT1 gate

Set R to the assumed share of the TCGA AML reference cohort above a threshold. Take its (100 − 100R)th percentile and count samples in each other tumor cohort at or above the same value. At R = 0.80, the log2 threshold is 6.873 and 79.77% of 173 AML samples qualify. The small difference arises from the finite sample. This checks the calculation. An overall-survival hazard ratio cannot identify the proportion of individuals who benefited, a predictive WT1 threshold, or a clinical companion diagnostic.

The 0.80 default echoes the 80% GPS-specific immune response reported in a blinded, randomly selected sample at the January 2025 interim analysis, but it is not derived from it. That figure measures immunogenicity in treated AML patients, with no published denominator. R is a threshold on tumor WT1 expression. Equating the two assumes that the responders were the highest expressers, which no published analysis establishes. See [corrections, entry 6](CORRECTIONS.md#6-the-two-regal-80s).

The amended REGAL protocol allowed any WT1 expression after an initial requirement for the first 20 patients. In the small phase 2 CR1 study, all patients had WT1-positive disease and 9/14 tested had an immune response in at least one assay. That measures immunogenicity among tested patients. Transferring bulk primary-tumor expression to minimal residual disease, other stages or other cancers is an additional assumption. MDS and ALL have a prevalence-based bridge. The model calculates no HLA gate and applies no tumor-to-normal expression filter. [Design paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC11760237/) · [Phase 2](https://pubmed.ncbi.nlm.nih.gov/29386195/) · [WT1 analysis](WT1_BIOLOGY.md)

## Dose, duration and price

The model uses REGAL's induction and booster schedule through week 52, every two months in year two and every three months thereafter while in remission. With 52 weeks per model year, week 52 starts year two. Each treatment window is half-open: count a scheduled dose at time t when 0 ≤ t < cap. This gives 14 doses in year one, 6 in year two and 4 in year three for someone who remains on therapy. A hypothetical $175,000 first year therefore implies $12,500 per dose. The model applies the same assumed USD price in both regions. [Registry, detailed description](https://clinicaltrials.gov/study/NCT04229979)

Each scheduled dose is weighted by the probability of remaining on treatment. Eleven rows use exponential survival with a supplied median or landmark. ALL uses a mixture curve: P(t) = c + (1 − c) × 2^(−t/m). Approximating its plateau c by 10-year PFS (0.309) and setting P(10.5 months) = 0.5 gives m = 5.66003 months. This retains nonrelapse deaths as events. The historical adult transplant cohort is an imperfect proxy for the mixed ALL row. Other toxicity, discontinuation, death or background treatment can also make relapse-based curves overstate paid doses. [ALL cohort](https://pmc.ncbi.nlm.nih.gov/articles/PMC8266681/)

GPS treatment caps in expansion indications are hypothetical reimbursement or protocol scenarios. Comparator trial durations provide precedents, without identifying why a future GPS regimen would stop. Removing the setting caps raises gross TAM from $18.60B to $25.76B within the **ten-year model horizon**, including changes to capped transplant rows.

## Escape and commercial access

For each setting the engine multiplies gross TAM by (1 − escape discount). LILAC's primary/metastatic tumor alterations and class II downregulation in AML sampled at post-transplant relapse inform biological sensitivity scenarios. Neither measures vaccine failure in remission. Single-allele loss can leave other presentation routes intact. The default 10%, 25% and 50% discounts are assumptions. Applying an escape discount on top of a response-derived estimate could count a mechanism twice, another reason to treat the WT1 gate solely as an expression scenario. [LILAC](https://www.nature.com/articles/s41588-023-01367-1) · [AML relapse](https://doi.org/10.1056/NEJMoa1808777)

The “uncontested” calculation retains all post-escape value in rows classified open and a user-set share (15% by default) in every other row, including partly occupied ones. Open describes a modeling classification: patients may still receive observation, off-label therapy, or other relevant care. Subgroup-specific US and EU5 options vary. The [comparator discontinuation rates](DATA_SOURCES.md#trials-competition-and-duration) help stress-test the input. They do not measure switchable share.

## Regional price sensitivity

The default $18.60B gross comprises $9.39B in the US and $9.21B in EU5 at identical prices. Holding US price and all patient inputs fixed, a hypothetical EU5 price at 75% of the US price gives $16.30B combined. At 50% it gives $14.00B. These sensitivities use regional incidence weights for each setting. A regional price ratio is not an observed GPS price.

## From TAM to valuation

A valuation would need indication-specific development and approval probabilities, timelines, uptake, geographic net prices, treatment costs and margins, patent life, royalties and discounting. Large gross TAM for a hypothetical expansion contributes no automatic revenue or equity value.
