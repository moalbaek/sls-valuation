"""The Python engine and the browser explorer must agree.

The explorer reimplements the model in JavaScript so it can recompute without a server.
That is a real duplication risk, so these tests pin the Python side to golden values and
check that the explorer's inlined data matches what the engine loaded.
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from slsval import load_indications, load_scenario  # noqa: E402
from slsval.dosing import gps_schedule  # noqa: E402
from slsval.duration import CureFraction, Exponential, expected_doses  # noqa: E402
from slsval.model import Portfolio  # noqa: E402


def portfolio(**overrides) -> Portfolio:
    rate = overrides.pop("responder_rate", None)
    sc = load_scenario("gps", responder_rate=rate, **overrides)
    return Portfolio(scenario=sc, indications=load_indications("gps"))


# --------------------------------------------------------------------- duration
def test_exponential_median_is_half_at_median():
    s = Exponential(median_months=12)
    assert s.at(12) == pytest.approx(0.5)


def test_exponential_landmark_fit_round_trips():
    s = Exponential.from_landmark(0.55, 24)
    assert s.at(24) == pytest.approx(0.55)
    assert s.median_months == pytest.approx(27.8, abs=0.1)


def test_cure_fraction_plateaus_at_cured_share():
    s = CureFraction(cured=0.59, median_months=5.3)
    assert s.at(10_000) == pytest.approx(0.59, abs=1e-9)


def test_cure_fraction_from_incidence_round_trips():
    # Synthetic relapse-only curve; not a PFS estimate in the presence of competing deaths.
    s = CureFraction.from_incidence(ever_relapse=0.41, relapsed_by=0.324, by_months=12)
    assert s.cured == pytest.approx(0.59)
    assert 1 - s.at(12) == pytest.approx(0.324, abs=1e-6)
    assert s.median_months == pytest.approx(5.3, abs=0.1)


def test_cap_truncates_doses():
    sched = gps_schedule()
    s = Exponential(median_months=36)
    assert (expected_doses(sched.dose_months, s, 2)
            < expected_doses(sched.dose_months, s, None))


# ----------------------------------------------------------------------- dosing
def test_gps_schedule_matches_regal_protocol():
    s = gps_schedule(year_one_price=175_000)
    assert s.doses_in_year(1) == 14
    assert s.doses_in_year(2) == 6
    assert s.doses_in_year(3) == 4
    assert s.price_per_dose == pytest.approx(12_500)


# ------------------------------------------------------------------------- gate
def test_gate_is_self_consistent_in_the_reference_indication():
    """AML's own share must equal the responder rate; that is how the gate is defined."""
    for rate in (0.50, 0.64, 0.80, 0.90):
        p = portfolio(responder_rate=rate)
        aml = p.scenario.gate.share("AML")
        assert aml == pytest.approx(rate, abs=0.012), f"rate={rate} gave {aml}"


def test_higher_responder_rate_never_shrinks_the_gate():
    shares = [portfolio(responder_rate=r).scenario.gate.share("Breast")
              for r in (0.5, 0.6, 0.7, 0.8, 0.9)]
    assert shares == sorted(shares)


# ------------------------------------------------------------------------ totals
GOLDEN = {  # at the shipped defaults: 80% responder rate, $175k, 15% intolerance
    "tam_musd": 18_518,
    "tam_after_escape_musd": 14_032,
    "uncontested_musd": 5_110,
}


def test_golden_totals():
    t = portfolio().totals()
    for k, want in GOLDEN.items():
        assert t[k] == pytest.approx(want, rel=0.002), f"{k}: {t[k]:,.0f} != {want:,}"


def test_removing_caps_only_increases_tam():
    base = portfolio().totals()["tam_musd"]
    uncapped = portfolio(ignore_caps=True).totals()["tam_musd"]
    assert uncapped > base


def test_escape_discount_only_decreases_tam():
    with_d = portfolio().totals()["tam_after_escape_musd"]
    without = portfolio(apply_escape_discount=False).totals()["tam_after_escape_musd"]
    assert without > with_d


def test_open_settings_are_not_carved_down():
    """An open indication's uncontested value is its full post-escape value."""
    for line in portfolio().lines:
        if line.indication.competition.is_open:
            assert line.uncontested == pytest.approx(line.tam_after_escape)


# --------------------------------------------------------------------- explorer
def _explorer_payload() -> dict:
    html = (ROOT / "tam_explorer.html").read_text(encoding="utf-8")
    m = re.search(r'<script id="slsval-data" type="application/json">(.*?)</script>',
                  html, re.S)
    assert m, "explorer has no data block; run scripts/build_explorer.py"
    return json.loads(m.group(1))


@pytest.mark.skipif(not (ROOT / "tam_explorer.html").exists(),
                    reason="explorer not built")
def test_explorer_data_matches_the_engine():
    payload = _explorer_payload()
    inds = load_indications("gps")
    assert len(payload["indications"]) == len(inds)
    for got, want in zip(payload["indications"], inds):
        assert got["key"] == want.key
        assert got["label"] == want.label
        assert got["applyCR2Eligibility"] == want.apply_cr2_eligibility
        assert got["share"] == pytest.approx(want.share_reaching_setting)
        assert got["cap"] == want.cap_years
        assert got["escape"] == pytest.approx(want.escape_discount)
        assert sum(got["incidence"].values()) == want.total_incidence


@pytest.mark.skipif(not (ROOT / "tam_explorer.html").exists(),
                    reason="explorer not built")
def test_explorer_schedule_matches_the_engine():
    payload = _explorer_payload()
    scenario = load_scenario("gps")
    sched = scenario.schedule
    assert payload["cr2EligibleShareDefault"] == scenario.cr2_eligible_share
    assert payload["yearOnePriceDefault"] == sched.doses_in_year(1) * sched.price_per_dose
    assert payload["dosesYearOne"] == sched.doses_in_year(1)
    assert len(payload["doseMonths"]) == len(sched.dose_months)
    for a, b in zip(payload["doseMonths"], sched.dose_months):
        assert math.isclose(a, b, abs_tol=1e-6)


def test_footer_rates_are_patient_weighted_not_column_means():
    """The totals row must weight Gate and $/patient by patients.

    A plain column mean would weight mesothelioma's ~1,000 patients the same as
    breast's 142,548 and overstate both rates badly. The explorer and the Markdown
    report both derive these from the sums, so pin the relationship here.
    """
    p = portfolio()
    t = p.totals()

    gate_w = t["addressable"] / t["patients_in_setting"]
    rev_w = t["tam_musd"] * 1e6 / t["addressable"]

    assert gate_w == pytest.approx(0.3731, abs=5e-4)
    assert rev_w == pytest.approx(201_817, rel=1e-3)

    # The guarded error: a column mean puts the gate at 66.1% because every setting contributes equally, even though
    # the number of people in each setting differs by orders of magnitude.
    naive_gate = sum(l.gate_share for l in p.lines) / len(p.lines)
    assert naive_gate - gate_w > 0.25

    # $/patient happens to differ by only ~2% here, and the weighted figure is the
    # higher of the two, so direction is not the test. The identity below is.
    naive_rev = sum(l.revenue_per_patient for l in p.lines) / len(p.lines)
    assert rev_w != pytest.approx(naive_rev, rel=1e-4)

    # And the weighted rates must reconstruct the totals they came from.
    assert gate_w * t["patients_in_setting"] == pytest.approx(t["addressable"])
    assert rev_w * t["addressable"] / 1e6 == pytest.approx(t["tam_musd"])

def test_cap_excludes_next_anniversary_and_short_horizons():
    sched = gps_schedule(horizon_years=1)
    assert len(sched.dose_months) == 14
    assert max(sched.dose_months) < 12
    s = Exponential(12)
    assert expected_doses([0, 6, 12], s, 1) == pytest.approx(1 + s.at(6))


def test_cr2_transplant_filter_changes_only_its_intended_row():
    base = portfolio().lines
    half = portfolio(cr2_eligible_share=0.5).lines
    assert sum(line.indication.apply_cr2_eligibility for line in base) == 1
    for original, adjusted in zip(base, half):
        factor = 0.5 if original.indication.apply_cr2_eligibility else 1.0
        assert adjusted.patients_in_setting == pytest.approx(original.patients_in_setting * factor)
        assert adjusted.tam_after_escape == pytest.approx(original.tam_after_escape * factor)


def test_exports_describe_effective_scenario():
    line = portfolio(ignore_caps=True, apply_escape_discount=False).lines[0].as_row()
    assert line["cap_years"] is None
    assert line["escape_discount"] == 0


def test_verified_cohorts_and_all_pfs():
    import csv

    with (ROOT / "data/reference/wt1_tumor_normal.csv").open() as f:
        rows = {r["indication"]: r for r in csv.DictReader(f)}
    assert rows["Soft tissue sarcoma"]["n_tum"] == "258"
    assert rows["Uterine carcinosarcoma"]["n_tum"] == "57"
    assert rows["AML"]["fold_median"] == ""
    p = portfolio()
    assert p.scenario.gate.share("Soft tissue sarcoma") == pytest.approx(89 / 258, abs=0.00005)
    curve = next(i.survival for i in p.indications if i.key == "ALL")
    assert curve.at(10.5) == pytest.approx(0.5, abs=1e-5)
    assert curve.at(120) == pytest.approx(0.309, abs=1e-5)
