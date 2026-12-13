#!/usr/bin/env python3
"""Generate the self-contained React explorer from the YAML and reference data.

The explorer recomputes everything in the browser, so the Python engine and the HTML
have to agree. `tests/test_parity.py` checks that they do at several scenarios.

    python scripts/build_explorer.py
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from slsval import load_indications, load_scenario  # noqa: E402

TEMPLATE = ROOT / "src" / "explorer_template.html"
OUT = ROOT / "tam_explorer.html"


def gate_lookup() -> dict:
    path = ROOT / "data" / "reference" / "wt1_gate_lookup.csv"
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    cols = [c for c in rows[0] if c not in ("responder_rate", "gate_log2")]
    table = {}
    for r in rows:
        rate = int(float(r["responder_rate"]))
        table[rate] = {"gate_log2": float(r["gate_log2"]),
                       **{c: float(r[c]) for c in cols if r[c] != ""}}
    return table


def survival_spec(ind) -> dict:
    s = ind.survival
    name = type(s).__name__
    if name == "Exponential":
        return {"kind": "exponential", "median": s.median_months}
    if name == "CureFraction":
        return {"kind": "cure", "cured": s.cured, "median": s.median_months}
    raise TypeError(name)


def main() -> int:
    scenario = load_scenario("gps")
    inds = load_indications("gps")
    sched = scenario.schedule

    payload = {
        "asset": scenario.asset,
        "doseMonths": [round(t, 6) for t in sched.dose_months],
        "yearOnePriceDefault": round(sched.price_per_dose * sched.doses_in_year(1), 2),
        "horizonYears": sched.horizon_years,
        "cr2EligibleShareDefault": scenario.cr2_eligible_share,
        "dosesYearOne": sched.doses_in_year(1),
        "responderRateDefault": scenario.gate.responder_rate,
        "intoleranceDefault": scenario.intolerance_share,
        "gateLookup": gate_lookup(),
        "indications": [
            {
                "key": i.key,
                "applyCR2Eligibility": i.apply_cr2_eligibility,
                "label": i.label,
                "setting": i.setting,
                "incidence": i.incidence,
                "share": i.share_reaching_setting,
                "survival": survival_spec(i),
                "cap": i.cap_years,
                "competition": i.competition.value,
                "soc": i.current_soc,
                "benchmark": i.benchmark,
                "escape": i.escape_discount,
                "confidence": i.confidence,
                "notes": " ".join(i.notes.split()),
            }
            for i in inds
        ],
    }

    html = TEMPLATE.read_text(encoding="utf-8")
    marker = "/*__SLSVAL_DATA__*/"
    if marker not in html:
        raise SystemExit(f"marker {marker} not found in {TEMPLATE}")
    html = html.replace(marker, json.dumps(payload, separators=(",", ":")))
    OUT.write_text(html, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(html):,} bytes, "
          f"{len(payload['indications'])} indications)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
