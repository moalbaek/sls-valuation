#!/usr/bin/env python3
"""Build the TAM for an asset and write CSV, Markdown and the explorer's JSON bundle.

    python scripts/build_tam.py --asset gps
    python scripts/build_tam.py --asset gps --responder-rate 0.64 --ignore-caps
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from slsval import load_indications, load_scenario, to_csv, to_markdown  # noqa: E402
from slsval.model import Portfolio  # noqa: E402


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--asset", default="gps")
    p.add_argument("--responder-rate", type=float, default=None,
                   help="assumed AML gate fraction (GPS lookup: 0.40 to 0.99)")
    p.add_argument("--cr2-eligible-share", type=float, default=None,
                   help="share of CR2 patients in the expected REGAL label: in CR2+ after "
                        "salvage and not going on to allo-SCT (0–1)")
    p.add_argument("--intolerance-share", type=float, default=None,
                   help="share of an occupied setting that cannot take the incumbent")
    p.add_argument("--ignore-caps", action="store_true",
                   help="remove scenario caps within the modeled schedule horizon")
    p.add_argument("--no-escape-discount", action="store_true")
    p.add_argument("--outdir", type=Path, default=ROOT / "outputs")
    args = p.parse_args()

    overrides = {}
    if args.cr2_eligible_share is not None:
        overrides["cr2_eligible_share"] = args.cr2_eligible_share
    if args.intolerance_share is not None:
        overrides["intolerance_share"] = args.intolerance_share
    if args.ignore_caps:
        overrides["ignore_caps"] = True
    if args.no_escape_discount:
        overrides["apply_escape_discount"] = False

    try:
        scenario = load_scenario(args.asset, responder_rate=args.responder_rate, **overrides)
    except ValueError as exc:
        p.error(str(exc))
    portfolio = Portfolio(scenario=scenario, indications=load_indications(args.asset))

    args.outdir.mkdir(parents=True, exist_ok=True)
    csv_path = to_csv(portfolio, args.outdir / f"{args.asset}_tam.csv")
    md = to_markdown(portfolio, args.outdir / f"{args.asset}_tam.md")

    bundle = {
        "asset": scenario.asset,
        "gate": scenario.gate.describe(),
        "price_per_dose": scenario.schedule.price_per_dose,
        "doses_year1": scenario.schedule.doses_in_year(1),
        "cr2_eligible_share": scenario.cr2_eligible_share,
        "intolerance_share": scenario.intolerance_share,
        "lines": [l.as_row() for l in portfolio.lines],
        "totals": portfolio.totals(),
    }
    (args.outdir / f"{args.asset}_bundle.json").write_text(
        json.dumps(bundle, indent=1), encoding="utf-8")

    print(md)
    print(f"\nwrote {csv_path.name}, {args.asset}_tam.md, {args.asset}_bundle.json "
          f"to {args.outdir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
