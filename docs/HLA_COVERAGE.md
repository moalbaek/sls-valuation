# GPS peptides and class I population coverage

Scripts and outputs: [`analysis/hla/`](../analysis/hla/)

## Identifying the peptides

The secondary literature names the four GPS peptides but never prints their sequences.
`analysis/hla/gps_peptides.py` derives them from UniProt P19544 (canonical WT1, 449 aa)
and cross-checks each against an IEDB record whose cited references are the
galinpepimut-S trial papers.

The numbering is self-validating: P19544 residues 126-134 are RMFPNAPYL, the canonical WT1
class I epitope.

| Peptide | Sequence | WT1 span | Type | IEDB |
|---|---|---|---|---|
| WT1-A1 | `YMFPNAPYL` | 126-134, R126Y | heteroclitic, class I | 158523 |
| WT1-122A1 long | `SGQAYMFPNAPYLPSCLES` | 122-140, R126Y | heteroclitic, class I+II | 868809 |
| WT1-331 long | `PGCNKRYFKLSHLQMHSRKHTG` | 328-349 | native, class II | 2187755 |
| WT1-427 long | `RSDELVRHHNMHQRNMTKL` | 427-445 | native, class II | 2187797 |

The module asserts that both heteroclitic substitutions revert cleanly to native WT1.
Run it to re-verify rather than trusting the transcription.

One oddity: the peptide named "331 long" actually spans 328-349. "427 long" matches
exactly. The 22-aa length and the GPS citations both match, so the nomenclature is loose
rather than the identification being wrong.

## Does the heteroclitic design work?

Yes, modestly. HLA-A\*02:01 binding goes from 11.1 nM for native RMFPNAPYL to 5.5 nM for
the YMFPNAPYL analog, a 2.03x gain, with a median of 2.05x across eight common A\*02
alleles. That independently corroborates the MSK design rationale rather than taking it on
faith.

## Class I population coverage

`analysis/hla/run_class1.py` scores every 8-11mer from the GPS peptides against every
class I allele in the IEDB frequency data using MHCflurry 2.5: 379,042 predictions.
`final2.py` computes coverage.

![Class I coverage](figures/gps_class1_coverage.png)

**13 of 124 common HLA-A/B alleles present WT1-A1 strongly (≤50 nM).** Seven are A\*02
family. Six are not: **A\*32:01 and five B\*15 members** (B\*15:02, :03, :10, :18, :25).

That matters because B\*15 and A\*32 are common precisely where A\*02 is rare. Predicted
CD8 coverage therefore flattens to **45-57% across almost every ancestry**, instead of
tracking A\*02:01 carriage, which ranges from 11.5% in South Asia to 48.4% in Europe.
Oceania is the sole outlier at 25%.

So the narrow bear case — "GPS is an A\*02:01 vaccine, so it can only work in half of
European patients and far fewer elsewhere" — is not supported by the binding data.

## The two-leg test

A heteroclitic vaccine needs both legs: the analog must prime, **and** the patient's HLA
must also present the **native** epitope on blasts. If an allele presents the analog but
not the native, you prime T cells against something the tumour never displays.

`analysis/hla/crossreact.py`: all 13 alleles pass both legs. A\*32:01 and B\*15:03 actually
bind the native slightly better than the analog.

## Three methodological traps

Each of these produced a wrong answer before being caught, and each would catch anyone
repeating the analysis:

1. **Percentile rank is a per-allele rank.** About 2% of *any* peptide set passes a 2%
   threshold for *every* allele, so "allele is hit by some window" is near-tautological and
   coverage saturates at 100%. Absolute affinity thresholds are required alongside it.
2. **Sweeping all 2,399 alleles in the frequency table** lets the pan-allele predictor
   extrapolate onto thousands of rare variants, saturating coverage again. The panel must
   be restricted to alleles reaching ≥1% frequency somewhere.
3. **HLA-E and HLA-G are in the frequency tables** but are non-classical and do not present
   conventional peptides to CD8 T cells. They must be excluded.

HLA-C is reported as a sensitivity column only. Including it pushes coverage to ~99%, which
is not credible: MHCflurry has thin HLA-C training data and HLA-C surface expression is
roughly an order of magnitude lower than A/B.

## What this does not establish

Binding is necessary and nowhere near sufficient. WT1 is a self-antigen and central
tolerance is the dominant obstacle; binding prediction is silent on it. Treat 45-57% as a
ceiling on the CD8 arm, not an expected response rate.

Class II was not assessed. MHCflurry is class I only, and the CD4 arm carries the two
native long peptides, which the IEDB records show as DR-restricted. DR binding is more
promiscuous, so CD4 coverage is probably broader — but that is an inference, not a result.

## Why this is not in the TAM model

The model does **not** apply an HLA gate, because REGAL did not HLA-select and the
analysis above suggests reach extends beyond A\*02. The work is kept here because it
answers a different question: whether the OS benefit could be concentrated in a subgroup.
The single most informative thing SELLAS could publish is OS or immune response broken out
by HLA type.
