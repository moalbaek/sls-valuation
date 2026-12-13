"""Check the actual browser calculations against the independent Python engine."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from dataclasses import replace
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from slsval import load_indications, load_scenario  # noqa: E402
from slsval.dosing import gps_schedule  # noqa: E402
from slsval.model import evaluate  # noqa: E402

# Per-indication edits, keyed by row label as the explorer stores them.
CR2 = "AML, 2nd+ remission"
POST_TX = "AML, post-transplant"
BREAST = "Breast, high risk"


@pytest.mark.skipif(shutil.which("node") is None, reason="Node is needed to execute browser math")
@pytest.mark.parametrize("overrides", [
    {},
    {"cr2EligibleShare": 0},
    {"cr2EligibleShare": 0.5, "responderRate": 0.64},
    {"applyEscape": False, "intolerance": 0},
    {"ignoreCaps": True, "yearOnePrice": 300_000, "intolerance": 0.5},
    {"perIndication": {CR2: {"cr2EligibleShare": 0.4, "yearOnePrice": 250_000, "responderRate": 0.9}}},
    {"perIndication": {
        POST_TX: {"ignoreCaps": True, "escape": 0.4, "share": 0.1},
        BREAST: {"applyEscape": False, "intolerance": 0.3, "responderRate": 0.6, "share": 0.05},
    }, "yearOnePrice": 120_000, "intolerance": 0.05},
])
def test_browser_calculation_steps_match_python(overrides):
    html = (ROOT / "tam_explorer.html").read_text(encoding="utf-8")
    payload = json.loads(re.search(
        r'<script id="slsval-data" type="application/json">(.*?)</script>', html, re.S
    ).group(1))
    cfg = {
        "responderRate": payload["responderRateDefault"],
        "cr2EligibleShare": payload["cr2EligibleShareDefault"],
        "yearOnePrice": payload["yearOnePriceDefault"],
        "intolerance": payload["intoleranceDefault"],
        "ignoreCaps": False,
        "applyEscape": True,
        **overrides,
    }
    # Execute the shipped model and dose breakdown functions, not a test rewrite.
    model = html.split("  // ---- model,", 1)[1].split("\n", 1)[1]
    model = model.split("  // ---- formatting", 1)[0]
    dose_years = html.split("  function doseYears(l) {", 1)[1]
    dose_years = "function doseYears(l) {" + dose_years.split("  function Calculation(p)", 1)[0]
    script = (
        'const fs = require("fs"); const {DATA, cfg} = JSON.parse(fs.readFileSync(0, "utf8"));\n'
        + model + dose_years
        + '\nconst result = compute(cfg); result.lines.forEach(l => l.doseYears = doseYears(l));'
        + '\nprocess.stdout.write(JSON.stringify(result));'
    )
    completed = subprocess.run(
        ["node", "-e", script], input=json.dumps({"DATA": payload, "cfg": cfg}),
        text=True, capture_output=True, check=True,
    )
    browser = json.loads(completed.stdout)
    # The Python engine has no per-indication settings, so evaluate each row
    # under its own scenario: the all-indications values plus that row's edits.
    indications = load_indications("gps")
    lines, scenarios = [], []
    for ind in indications:
        own = {**cfg, **cfg.get("perIndication", {}).get(ind.label, {})}
        scenario = load_scenario(
            "gps", responder_rate=own["responderRate"],
            cr2_eligible_share=own["cr2EligibleShare"],
            schedule=gps_schedule(year_one_price=own["yearOnePrice"],
                                  horizon_years=payload["horizonYears"]),
            intolerance_share=own["intolerance"], ignore_caps=own["ignoreCaps"],
            apply_escape_discount=own["applyEscape"],
        )
        ind = replace(ind, share_reaching_setting=own.get("share", ind.share_reaching_setting),
                      escape_discount=own.get("escape", ind.escape_discount))
        lines.append(evaluate(ind, scenario))
        scenarios.append((scenario, own))
    assert len(browser["lines"]) == len(lines)
    for got, want, (scenario, own) in zip(browser["lines"], lines, scenarios):
        assert got["label"] == want.indication.label
        assert sorted(got["settings"]["edited"]) == sorted(cfg.get("perIndication", {}).get(want.indication.label, {}))
        for field, expected in {
            "incidenceTotal": want.indication.total_incidence,
            "share": want.indication.share_reaching_setting,
            "eligibilityFactor": want.eligibility_factor,
            "inSetting": want.patients_in_setting,
            "gate": want.gate_share,
            "addressable": want.addressable,
            "doses": want.doses,
            "perDose": scenario.schedule.price_per_dose,
            "revenuePerPatient": want.revenue_per_patient,
            "tam": want.tam,
            "effectiveEscape": want.effective_escape_discount,
            "afterEscape": want.tam_after_escape,
            "uncontested": want.uncontested,
        }.items():
            # The shipped dose-month data is rounded to six decimal places.
            assert got[field] == pytest.approx(expected, rel=1e-6, abs=1e-8), (got["label"], field)
        assert got["effectiveCapYears"] == want.effective_cap_years
        assert got["retainedShare"] == (1 if want.indication.competition.is_open else own["intolerance"])
        assert sum(y["expected"] for y in got["doseYears"]) == pytest.approx(want.doses, rel=1e-6)
        horizon = scenario.schedule.horizon_years
        cap = want.effective_cap_years
        limit = horizon if cap is None else min(cap, horizon)
        scheduled = sum(t < limit * 12 for t in payload["doseMonths"])
        assert sum(y["scheduled"] for y in got["doseYears"]) == scheduled
    assert browser["totals"]["tam"] == pytest.approx(sum(l.tam for l in lines), rel=1e-6)
    assert browser["totals"]["afterEscape"] == pytest.approx(sum(l.tam_after_escape for l in lines), rel=1e-6)
    assert browser["totals"]["uncontested"] == pytest.approx(sum(l.uncontested for l in lines), rel=1e-6)


def test_unedited_rows_match_the_portfolio_engine():
    """With no per-indication edits, the per-row evaluation above is the plain Portfolio."""
    from slsval.model import Portfolio

    p = Portfolio(load_scenario("gps"), load_indications("gps"))
    rows = [evaluate(i, p.scenario) for i in load_indications("gps")]
    assert sum(l.tam for l in rows) == pytest.approx(p.totals()["tam_musd"] * 1e6)
