# SLS valuation

A reusable addressable-market framework for SELLAS Life Sciences (NASDAQ: **SLS**) assets,
built around galinpepimut-S (GPS) and structured so SLS009 and an rNPV layer can be added
without rewriting the engine.

**[Open the TAM explorer](tam_explorer.html)** — interactive, recomputes in the browser.

> [!IMPORTANT]
> This is a **gross TAM at 100% market share**. It is not a forecast and it is not an
> rNPV. There is no probability of success, no time discounting, no launch timing and no
> competitive share assumption anywhere in it. Several funnel fractions are estimates
> rather than registry data, and the biomarker gate rests on a REGAL responder rate that
> **has never been published**. Read `confidence` on every row and the per-indication
> notes before quoting any number from it.

> [!WARNING]
> **How this was made, and what that means for you.** The analysis, code and
> documentation here were written by Claude (Anthropic) in a working session, with me
> setting the direction, pushing back, and deciding what went in. Treat that as a reason
> to check it, not a reason to dismiss it, and not a reason to trust it.
>
> Two things follow. First, it is built to be checked rather than believed:
> [DATA_SOURCES.md](docs/DATA_SOURCES.md) lists every input, and `scripts/` rebuilds every
> number from the committed data with no network access. Second,
> [CORRECTIONS.md](docs/CORRECTIONS.md) logs twelve material errors found and fixed along
> the way, one of which moved a single indication by a factor of 56. Five were caught by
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
finance or biotech. Figures are current as of the REGAL readout on 18 November 2026.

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

At the shipped defaults (80% responder rate, $175k year-one price, 15% intolerance
carve-out), across 12 indications in US + EU5:

| | |
|---|---|
| Headline TAM | **$23.2B** |
| After antigen-escape discount | **$17.5B** |
| Uncontested | **$5.97B** |
| Open settings only | **$3.94B** |
| The REGAL setting alone | **$0.75B** |

The approved indication is the smallest meaningful line in the model. Everything else
depends on expansion, and half the headline sits in two settings that already have
entrenched incumbents.

## Why the framework is shaped this way

Three things make a maintenance-asset TAM easy to get badly wrong, and each one is a
separate, swappable component here:

**The biomarker gate is derived, not assumed.** REGAL enrolled AML patients without
selecting on WT1. If a fraction R of them benefit, the WT1 level at which the drug works
must be the (100−R)th percentile of the AML distribution. Set the gate there and ask what
share of each other indication clears it. The self-consistency check is that AML's own
share comes back equal to R, which `tests/test_parity.py` enforces.

**Duration has two regimes.** Hematology maintenance doses until relapse, so median
relapse-free survival drives it. Adjuvant solid tumors have a large cured fraction, so
duration is set by a treatment cap instead and the RFS figure barely matters. An
exponential cannot represent a cured fraction, so `CureFraction` exists alongside
`Exponential`. Using the wrong one misstates post-transplant revenue per patient by ~90%.

**The cap is economic, not clinical.** The caps on the comparators (abemaciclib 2 years,
pembrolizumab 17 cycles) exist largely because of cumulative toxicity, and that reason
does not transfer to GPS, whose own REGAL protocol is uncapped. What replaces toxicity as
the binding constraint is payer pressure on indefinite therapy in probably-cured patients.
The explorer has a switch; removing caps everywhere adds $7B.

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
pip install -r requirements.txt
python scripts/build_tam.py --asset gps
python scripts/build_tam.py --asset gps --responder-rate 0.64 --ignore-caps
python scripts/build_explorer.py
python -m pytest tests/ -q
```

The explorer is a single self-contained HTML file. It loads React from cdnjs, which is
the one difference from the Regal_modeling explorer: that one is fully offline, this one
needs network on first load.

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

The REGAL Phase 3 read out on 18 November 2026: median OS 24.0 vs 14.7 months,
HR 0.59, p=0.035, n=126. The binary has passed, which is why this repository sizes an
opportunity rather than estimating a probability of success.

## License

MIT, so the code carries no warranty. Public information only. See the warning
at the top of this file before using any of it.
