# Data sources

Every external input, where it came from, how it was pulled, and what it is trusted for.
Anything not listed here is an assumption, and assumptions live in
`data/indications/*.yaml` with a `confidence` field and a `notes` string.

## Sequence and epitope

| Source | Used for | Access |
|---|---|---|
| **UniProt P19544** | Canonical WT1, 449 aa. All four GPS peptides are derived from it by position. | REST, `analysis/hla/gps_peptides.py` |
| **IEDB** epitope records 158523, 868809, 2187755, 2187797 | Independent confirmation that each derived sequence matches a record whose cited references are the galinpepimut-S trial papers. | web lookup, hard-coded with ID |
| **IEDB** allele frequency tables | Population coverage by ancestry (Hardy-Weinberg). | bundled with the IEDB population-coverage tool |

Self-validating check: P19544[126:134] must equal `RMFPNAPYL`. `gps_peptides.py` asserts
this and asserts that both heteroclitic substitutions revert cleanly to native WT1.

**Caution.** The IEDB frequency tables ship as pickles. They were opcode-scanned before
loading (`collections.OrderedDict` only, benign). Do not unpickle them blind.

## Binding prediction

**MHCflurry 2.5.40**, CPU-only, pan-allele class I. 379,042 predictions over every 8-11mer
window of the four GPS peptides against 124 alleles reaching ≥1% frequency in at least one
ancestry. `analysis/hla/run_class1.py`.

Trusted for: relative ranking of alleles, and the native-vs-analog comparison, where both
legs run through the same model and systematic error cancels.

Not trusted for: absolute response prediction. Binding is necessary and nowhere near
sufficient for a self-antigen. Class II is not covered at all — MHCflurry is class I only.

## Expression

**UCSC Xena TOIL** is the only expression source the model's ratios use.

This matters more than anything else in this file. TOIL reprocesses TCGA tumours and GTEx
normals through a single pipeline, so tumour and normal are on the same scale. Mixing TCGA
RSEM with Human Protein Atlas nTPM produces ratios that are arithmetically valid and
biologically meaningless — see [CORRECTIONS.md](CORRECTIONS.md#1-rsem-vs-ntpm), where that
error moved ovarian by a factor of 56.

- `analysis/wt1/toil_wt1.py` — pull WT1 per sample
- `analysis/wt1/toil_ratios.py` — tumour:normal and tumour:adjacent-normal fold changes
- `analysis/wt1/selected_ratios.py` — the same for the biomarker-selected subset
- `analysis/wt1/responder_gate.py` — maps a responder rate to a WT1 percentile threshold,
  producing `data/reference/wt1_gate_lookup.csv`

Two traps, both of which silently return empty rather than erroring:

1. AML samples are `Primary Blood Derived Cancer - Peripheral Blood`, not `Primary Tumor`.
2. Xena phenotype fields return integer codes; decode with `xena.field_codes`.

**Human Protein Atlas** and **GTEx** are used only for the qualitative normal-tissue
expression pattern in [WT1_BIOLOGY.md](WT1_BIOLOGY.md) and
[DISCLOSURE_AUDIT.md](DISCLOSURE_AUDIT.md). They are never divided into TCGA values.

**cBioPortal** (TCGA PanCancer Atlas; BeatAML `aml_ohsu_2022`) for the ASXL1 mechanism
test in `analysis/beataml/mech_test.py`. Note the sample list id is
`aml_ohsu_2022_rna_seq_mrna` — the `_v2_` form that appears in older documentation is
invalid.

**BeatAML drug-response data is Git-LFS** and could not be fetched in this environment, so
the ASXL1/alvocidib hypothesis was tested against published results plus a cBioPortal
expression proxy rather than against the primary ex-vivo data.

## Trial and clinical

| Source | Used for |
|---|---|
| **ClinicalTrials.gov NCT04229979** (REGAL) | Design, endpoints, and inclusion criterion 6 (transplant-ineligible only). Retrieved via the Clinical Trials MCP tool. |
| **PubMed / PMC** | RFS and comparator benchmarks per indication. Abstracts where full text was unavailable. |
| **PMID 37916386** (Haematologica 2023) | ASXL1 associated with alvocidib sensitivity, n=45 high-risk MDS, p=0.0100. |

Published figures carried into the model, with the source recorded in each indication's
`notes` field:

- **QUAZAR** oral azacitidine AML maintenance: RFS 10.2 vs 4.8 months, median 12 cycles on
  treatment. The main efficacy benchmark for the AML maintenance comparison.
- **Post-transplant AML**: 2-year leukaemia-free survival ~55%, fitted as a landmark rather
  than a quoted median. This is what forced the 18 → 28 month correction.
- **ALL**: a 180-patient series giving relapse 32.4% at 1 year, 40.0% at 5 years, 41% at
  10 years. Plateau after 5 years, so fitted as a cure fraction (59% cured, relapsers
  median 5.3 months). 79% of relapses fall inside 12 months.
- **MDS**: unresolved. Reported RFS spans 5-80 months depending on IPSS-R stratification
  and conditioning intensity. Carried as low confidence with no defensible point estimate.
- **HLA LOH**: pan-cancer 17-18%, total genetic immune escape 24-26% (Nature Genetics 2023,
  n=6,319). Post-transplant HLA loss 23% haploidentical / 12% MMUD / 4% MUD / 0% cord.
  Class II downregulation 30-50% at post-transplant AML relapse.

**Incidence** figures are SEER and equivalent EU registry estimates for US + EU5, entered
per indication in `data/indications/gps.yaml` rather than pulled live. They are the least
interesting number in the model and the easiest to check.

## Pricing

`price_per_year` defaults to **$175,000**, the user's stated anchor for IO maintenance
therapy pricing, not an observed SELLAS figure. `per_dose_from_year_one` derives $12,500
per dose from $175k ÷ 14 year-one doses under the REGAL schedule, which is what lets
duration modelling work at all. Everything downstream scales linearly in price, so it is
exposed as a slider in the explorer.

## Reproducing

```
pip install -r requirements.txt
python3 scripts/build_tam.py --asset gps
python3 scripts/build_explorer.py
pytest tests/ -q
```

`scripts/` runs off the committed `data/reference/*.csv`, so it needs no network. The
`analysis/` scripts do hit the network and are slow; they are kept for provenance, not for
the build path.

## What is deliberately absent

No proprietary datasets, no paywalled extractions, no SELLAS non-public material. Every
input above is publicly retrievable, which is the point — the whole model should be
reproducible by someone who distrusts it.
