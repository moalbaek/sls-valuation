# SLS valuation

A reusable addressable-market framework for SELLAS Life Sciences (NASDAQ: **SLS**) assets,
built around galinpepimut-S (GPS) and structured so SLS009 and an rNPV layer can be added
without rewriting the engine.

**[Open the TAM explorer](https://moalbaek.github.io/sls-valuation/)** — interactive, recomputes in the browser.

> [!IMPORTANT]
> This is a **gross addressable market at 100% share** for one year's treatment-setting
> entries, valued over their modeled courses. One patient may enter several settings.
> The WT1 gate, future price, treatment duration and market access are assumptions.
> Development probabilities, launch timing, uptake and discounting would be required for an rNPV.

> [!WARNING]
> **How this was made, and what that means for you.** The original analysis, code and
> documentation were written by Claude (Anthropic) in a working session, with me
> setting the direction, pushing back, and deciding what went in. Treat that as a reason
> to check it, not a reason to dismiss it, and not a reason to trust it.
>
> Two things follow. First, it is built to be checked rather than believed:
> [DATA_SOURCES.md](docs/DATA_SOURCES.md) lists every input, and `scripts/` rebuilds every
> number from the committed data with no network access. Second,
> [CORRECTIONS.md](docs/CORRECTIONS.md) logs the original twelve findings and the subsequent source audit. Along
> the way, one correction changed an expression ratio by a factor of 56. Five original findings were caught by
> me rather than by the model. There is no reason to believe that list is finished.
>
> **Use at your own risk.** No warranty, express or implied. Nothing here is investment
> advice, a recommendation to buy or sell any security, or medical advice.

## Disclosure of interest

I am long SELLAS Life Sciences (NASDAQ: SLS) in shares, and have been for over a year,
which is well before this repository existed. I may add to, trim or exit that position at
any time, and nothing here will be updated when I do.

That is a conflict and it runs in one direction: this repository sizes an opportunity, and
a bigger number suits my position. Read it that way. The evidence cutting against me is in
here on purpose: the four indications that express less WT1 than their matched normal
tissue, the mechanistic objection to ALL, the MDS figure I could not resolve, and a
[corrections log](docs/CORRECTIONS.md) that exists because these numbers have been wrong
repeatedly and in both directions.

I have no relationship with SELLAS, am not compensated by anyone for this work, and none of
it rests on non-public information. Every input is listed in
[DATA_SOURCES.md](docs/DATA_SOURCES.md).

This is not investment advice or a recommendation to buy or sell any security.

Written in December 2026 by an amateur investor with no professional background in
finance or biotech. REGAL reported topline results on 17 November 2026. The source audit is dated 13 December 2026.

## What it computes

```
incidence (US + EU5)
  -> share reaching the low-disease-burden setting
  -> biomarker gate
  -> revenue per patient  (dose schedule x duration model x price)
  -> TAM
  -> antigen-escape discount
  -> competitive carve-out
  -> uncontested TAM
```

At the shipped defaults (80% assumed AML expression gate fraction, $175k year-one price, 15% intolerance
carve-out), across 12 indications in US + EU5:

| | |
|---|---|
| Headline TAM | **$18.60B** |
| After antigen-escape discount | **$14.08B** |
| Uncontested | **$5.12B** |
| Open settings only | **$3.53B** |
| CR2+ gross, assuming every CR2 patient is in the expected REGAL label | **$0.75B** |

GPS is investigational. The CR2 line uses the sponsor’s broad CR2 funnel and assumes the
whole CR2 population falls in the expected REGAL label (not going on to allogeneic
transplant) by default. At 50% it is **$373M gross**
and **$336M after escape**. The $6.36B breast and $2.65B ovarian lines are hypothetical expansions.

## What drives the result

- **WT1.** The model applies a chosen TCGA AML percentile to other tumor cohorts. The 80% default is a scenario. REGAL removed the WT1 entry requirement after the first 20 patients, and its OS result does not identify a predictive threshold. [Design paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC11760237/)
- **Duration and price.** Expected doses reflect a modeled event-free curve and treatment cap. A full initial year contains 14 doses at an assumed $12,500 each in both regions. Removing setting caps gives $25.76B within the ten-year schedule.
- **Competition.** “Uncontested” retains 100% of post-escape value in open settings and 15% in all others. Discontinuation data in selected comparator populations provide context for that assumption. [Sources and remaining gaps](docs/DATA_SOURCES.md)

## Layout

```
data/assets/gps.yaml            asset: schedule, price, gate, peptide sequences
data/assets/sls009.yaml         asset stub, structurally complete, numbers are TODO
data/indications/gps.yaml       the 12 indications, with sources and confidence
data/reference/*.csv            generated: WT1 gate lookup, tumor:normal differentials
src/slsval/                     the engine
src/explorer_template.html      React explorer source; data is injected at build
scripts/build_tam.py            CSV + Markdown + JSON bundle
scripts/build_explorer.py       regenerates tam_explorer.html from the YAML
analysis/                       the working scripts that produced data/reference/*.csv
docs/                           the full analysis behind the numbers
tests/                          golden totals, gate self-consistency, engine/UI parity
```

## Running it

```bash
pip install -r requirements.txt pytest
python scripts/build_tam.py --asset gps
python scripts/build_tam.py --asset gps --responder-rate 0.64 --cr2-eligible-share 0.50 --ignore-caps
python scripts/build_explorer.py
python -m pytest tests/ -q
```

The explorer is a single self-contained HTML file. It loads React from cdnjs, which is
the one difference from the Regal_modeling explorer: that one is fully offline, this one
needs network on first load.

The indication table shows the case counts, setting fractions, the CR2 share in the REGAL label,
expected doses, price per dose and applied market reductions alongside the results. Select
**Inputs & math** on any row to set that indication's own inputs (share reaching the
setting, WT1 gate scenario, price, escape cut and switch, treatment cap, retained share,
and on the CR2 row the % of CR2 patients in the expected REGAL label) and to see its
live calculation, yearly dose breakdown, assumptions and source links. The controls at the
top set every indication you have not edited; edited values are marked • and can be reset
per input, per row or all at once. **Reset all settings** returns every control and
indication input to its default. Edits are not saved between visits.
**Show calculation inputs** switches between the full table and a compact view.
Counts are setting entries and may include repeat individuals.

## Documentation

| | |
|---|---|
| [METHODOLOGY.md](docs/METHODOLOGY.md) | how every number in the model is derived |
| [WT1_BIOLOGY.md](docs/WT1_BIOLOGY.md) | pan-cancer expression triage and the tumor:normal work |
| [HLA_COVERAGE.md](docs/HLA_COVERAGE.md) | GPS peptide identification and class I population coverage |
| [DISCLOSURE_AUDIT.md](docs/DISCLOSURE_AUDIT.md) | SELLAS claims checked against primary data |
| [CORRECTIONS.md](docs/CORRECTIONS.md) | analyses that were wrong and what changed them |
| [DATA_SOURCES.md](docs/DATA_SOURCES.md) | provenance for every input |

## Extending to SLS009

`data/assets/sls009.yaml` is a complete stub. The engine already handles it: swap
`PercentileGate` for `PrevalenceGate` (ASXL1 mutation prevalence) and `gps_schedule` for
`continuous_schedule`. What it needs is its own `data/indications/sls009.yaml`, because
SLS009 treats active disease rather than maintaining remission, so the settings are
relapsed/refractory and frontline-combination AML, and the duration model is
time-to-progression rather than relapse-free survival. **Do not reuse the GPS indication
file.**

## Status

On November 17, 2026 SELLAS reported that REGAL met its primary endpoint in 126 randomized
patients after 80 deaths. Median OS was 24.0 vs 14.7 months (HR 0.59, two-sided p=0.035).
SELLAS described preparations for a first-half 2027 BLA submission. Approval and expansion
remain future events. [SEC-filed announcement](https://www.sec.gov/Archives/edgar/data/1390478/000110465926128825/tm2629947d1_ex99-1.htm)

## License

MIT, so the code carries no warranty. Public information only. See the warning
at the top of this file before using any of it.
