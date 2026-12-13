# GPS peptides and class I population coverage

Scripts and outputs: [`analysis/hla/`](../analysis/hla/)

## Identifying the peptides

The MSK clinical protocol prints all four administered sequences, which match the table
below. The local script also verifies them against its WT1 reference string. The primary
protocol provides a direct check on peptide identity. [Protocol, p. 6](https://cdn.clinicaltrials.gov/large-docs/37/NCT01827137/Prot_SAP_000.pdf#page=6)

The numbering is self-validating: P19544 residues 126-134 are RMFPNAPYL, the canonical WT1
class I epitope.

| Peptide | Sequence | WT1 span | Type | IEDB |
|---|---|---|---|---|
| WT1-A1 | `YMFPNAPYL` | 126-134, R126Y | heteroclitic, class I | 158523 |
| WT1-122A1 long | `SGQAYMFPNAPYLPSCLES` | 122-140, R126Y | heteroclitic, class I+II | 868809 |
| WT1-331 long | `PGCNKRYFKLSHLQMHSRKHTG` | 328-349 | native, class II | 2187755 |
| WT1-427 long | `RSDELVRHHNMHQRNMTKL` | 427-445 | native, class II | 2187797 |

The module checks the two modified peptides against their native WT1 windows.
Run it to re-verify rather than trusting the transcription.

One oddity: the peptide named "331 long" actually spans 328-349. "427 long" matches
exactly. The 22-aa length and the GPS citations both match, so the nomenclature is loose
rather than the identification being wrong.

## Predicted affinity

The stored MHCflurry predictions for HLA-A\*02:01 are 11.1 nM for the native peptide
and 5.5 nM for the analog. The ratio is 2.03 on this allele. Across the **seven**
A\*02 strong binders in the [paired output](../analysis/hla/crossreactivity_check.csv), the
median ratio is 2.07. These are model outputs, with no measured binding or clinical
response in this calculation.

## Class I population coverage

`analysis/hla/run_class1.py` scores every 8-11mer from the GPS peptides against every
class I allele in the IEDB frequency data using MHCflurry 2.5: 379,042 predictions.
`final2.py` computes coverage.

![Class I coverage](figures/gps_class1_coverage.png)

**13 of 124 common HLA-A/B alleles meet both WT1-A1 cutoffs (predicted affinity ≤50 nM and rank ≤0.5%).** Seven are A\*02
family. Six are not: **A\*32:01 and five B\*15 members** (B\*15:02, :03, :10, :18, :25).

That matters because B\*15 and A\*32 are common precisely where A\*02 is rare. Predicted
CD8 coverage therefore flattens to **45-57% across almost every ancestry**, instead of
tracking A\*02:01 carriage, which ranges from 11.5% in South Asia to 48.4% in Europe.
Oceania is the sole outlier at 25%.

These are modeled carrier fractions. Whether any given allele supports a clinical response remains an empirical question.

## The two-leg test

A heteroclitic vaccine needs both legs: the analog must prime, **and** the patient's HLA
must also present the **native** epitope on blasts. If an allele presents the analog but
not the native, you prime T cells against something the tumor never displays.

`analysis/hla/crossreact.py`: all 13 meet the analog cutoff and a separate, more permissive native affinity cutoff of 500 nM. These predictions do not demonstrate T-cell cross-recognition. A\*32:01 and B\*15:03 actually
bind the native slightly better than the analog.

## Three methodological traps

Each of these produced a wrong answer before being caught, and each would catch anyone
repeating the analysis:

1. Ranks depend on an allele-specific background distribution. A fixed percentage of an arbitrary candidate set need not pass. Report absolute affinity and rank thresholds together.
2. The scoring sweep and the frequency filter are separate. The final A/B panel retained alleles reaching 1% in at least one of eight reference populations.
3. The person-level calculation assumes Hardy–Weinberg equilibrium within loci and independence across loci. Linkage disequilibrium, ancestry sampling and incomplete coverage of rare alleles can affect estimates.

For the worldwide frequency group the strict single-peptide A/B estimate is 55.9%, the
moderate A/B estimate is 94.6%, and the strict A/B/C sensitivity is 99.6%. These results
depend on the allele panel, binding thresholds and peptide under test. Class II, processing,
tumor presentation and functional response are unmeasured. The strict estimate cannot
bound clinical CD8 responses to the full product. [Coverage table](../analysis/hla/gps_class1_population_coverage.csv)


## Why this is not in the TAM model

The model does **not** apply an HLA gate, because REGAL did not HLA-select and the
analysis above suggests reach extends beyond A\*02. The work is kept here because it
answers a different question: whether the OS benefit could be concentrated in a subgroup.
The single most informative thing SELLAS could publish is OS or immune response broken out
by HLA type.
