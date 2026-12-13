# Disclosure audit

## Adult tissues and the “20+” opportunity

Slide 6 of the November 2026 presentation says WT1 is absent from adult tissues and describes potential in over 20 cancers. The sponsor's science page uses the narrower phrase “almost disappears.” HPA classifies WT1 RNA as tissue enhanced (elevated, though short of its stricter “tissue enriched” category) in several normal adult tissues, including endometrium, fallopian tube and ovary, and describes nuclear protein staining in selected tissues. This contradicts the absolute wording on slide 6. Bulk RNA, protein staining, presentation of an epitope and clinical benefit are distinct measurements. The model's cross-tissue RNA comparisons establish neither a local antigen sink nor the safety or efficacy of GPS in expansion populations. [November deck, p. 6](https://s203.q4cdn.com/139585304/files/doc_presentations/2026/Nov/Sellas-Corporate-Overview-November-2026.pdf#page=6) · [Sponsor science page](https://sellaslifesciences.com/science/) · [Human Protein Atlas](https://v24.proteinatlas.org/ENSG00000184937-WT1/tissue)

Detectable tumor WT1 is a rationale for investigation. The trial and model each require a specific disease stage, available patients and sufficient therapeutic benefit. The model includes 12 settings across fewer than 12 distinct diseases. Its tissue differentials are descriptive and have no direct arithmetic effect on TAM. [Expression analysis](WT1_BIOLOGY.md)

## HLA coverage

Slide 7 describes applicability to about 90% of human HLA types. Allele counts, the proportion of people carrying a predicted binder, and treatment response have different denominators. The repository's strict HLA-A/B single-peptide calculation estimates 55.9% worldwide (24.9% in Oceania). At a more permissive threshold the same A/B calculation gives 94.6% worldwide. Class II was outside that calculation. These estimates cannot independently establish or refute 90% clinical coverage. The alleles, cutoff, class and weighting used for the sponsor figure would allow a like-for-like comparison. [Deck, p. 7](https://s203.q4cdn.com/139585304/files/doc_presentations/2026/Nov/Sellas-Corporate-Overview-November-2026.pdf#page=7) · [Model results](../analysis/hla/gps_class1_population_coverage.csv)

## REGAL population, endpoints and safety

- REGAL tested maintenance after second or later remission following salvage therapy in patients unable to undergo allo-SCT at entry. Earlier transplantation was permitted in specified circumstances. This differs from preventive maintenance immediately following allo-SCT. The CR2 model explicitly exposes the unknown transplant restriction. [Design paper, eligibility](https://pmc.ncbi.nlm.nih.gov/articles/PMC11760237/)
- The original protocol required WT1 expression. No screen failures due to absent WT1 were reported among the first 20 enrolled. The protocol was amended to allow any WT1 expression. This experience cannot validate a cross-cancer expression cutoff. [Design paper, §2.1](https://pmc.ncbi.nlm.nih.gov/articles/PMC11760237/)
- The ClinicalTrials.gov record posted October 1, 2025 lists LFS and OS/LFS landmark rates as secondary outcome measures. The design paper explicitly classifies antigen-specific T-cell response as **exploratory** (§2.2.3). The November 2026 sponsor release includes immune dynamics in its description of secondary endpoints. The reviewed public documents use different classifications. The final protocol/SAP would resolve the hierarchy. None of these materials supplies a REGAL clinical responder fraction. [Registry](https://clinicaltrials.gov/study/NCT04229979) · [Design paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC11760237/) · [SEC exhibit](https://www.sec.gov/Archives/edgar/data/1390478/000110465926128825/tm2629947d1_ex99-1.htm)
- The sponsor described treatment-related AEs as predominantly grade 1/2, most commonly injection-site reactions, with no new safety signals. The release did not establish zero serious events or future safety in combinations. The reported primary endpoint was OS (HR 0.59, two-sided p=0.035). An HR measures relative event hazard, and gives neither an individual responder fraction nor an absolute mortality reduction. [SEC exhibit](https://www.sec.gov/Archives/edgar/data/1390478/000110465926128825/tm2629947d1_ex99-1.htm)

## Post-transplant hypothesis

Reduced class II expression was seen at relapse in 17/34 paired post-transplant AML cases. Selection at relapse limits transfer to patients vaccinated in remission. The size of any GPS-specific effect, and whether it differs by HLA or WT1 expression, would require subgroup data with denominators and uncertainty estimates. [Paired study](https://doi.org/10.1056/NEJMoa1808777)

## Scope and status

**The author is long SLS in shares.** This page criticises the disclosures of a company
he owns, which cuts against his own position rather than for it, but the interest is
disclosed either way. See the [README](../README.md) for the full statement.

The original audit was written by Claude (Anthropic) as part of the work described in the
[README](../README.md), whose warning applies in full here and matters more on this
page than anywhere else in the repository.

This is an outside reconstruction from public sources as of December 2026. It is not an
allegation of securities fraud and no determination of materiality under securities law is
intended or implied. Claims may have been updated or corrected in materials published after
the dates checked. Verify against current filings before relying on any of it.
