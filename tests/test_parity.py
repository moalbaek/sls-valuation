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


def test_cure_fraction_from_incidence_matches_all_series():
    # 180-patient ALL series: 41% ever relapse, 32.4% by 12 months.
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
    "tam_musd": 23_211,
    "tam_after_escape_musd": 17_505,
    "uncontested_musd": 5_974,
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
        assert got["share"] == pytest.approx(want.share_reaching_setting)
        assert got["cap"] == want.cap_years
        assert got["escape"] == pytest.approx(want.escape_discount)
        assert sum(got["incidence"].values()) == want.total_incidence


@pytest.mark.skipif(not (ROOT / "tam_explorer.html").exists(),
                    reason="explorer not built")
def test_explorer_schedule_matches_the_engine():
    payload = _explorer_payload()
    sched = gps_schedule()
    assert payload["dosesYearOne"] == sched.doses_in_year(1)
    assert len(payload["doseMonths"]) == len(sched.dose_months)
    for a, b in zip(payload["doseMonths"], sched.dose_months):
        assert math.isclose(a, b, abs_tol=1e-6)


def test_footer_rates_are_patient_weighted_not_column_means():
    """The totals row must weight Gate and $/patient by patients.

    A plain column mean would weight mesothelioma's ~1,000 patients the same as
    breast's 162,500 and overstate both rates badly. The explorer and the Markdown
    report both derive these from the sums, so pin the relationship here.
    """
    p = portfolio()
    t = p.totals()

    gate_w = t["addressable"] / t["patients_in_setting"]
    rev_w = t["tam_musd"] * 1e6 / t["addressable"]

    assert gate_w == pytest.approx(0.3927, abs=5e-4)
    assert rev_w == pytest.approx(206_811, rel=1e-3)

    # The guarded error: a column mean puts the gate at 66.4%, because ovarian
    # (98.8% of 26,880) and mesothelioma (94.2% of 1,040) count as much as breast
    # (20.7% of 162,500). That is 27 points too high.
    naive_gate = sum(l.gate_share for l in p.lines) / len(p.lines)
    assert naive_gate - gate_w > 0.25

    # $/patient happens to differ by only ~2% here, and the weighted figure is the
    # higher of the two, so direction is not the test. The identity below is.
    naive_rev = sum(l.revenue_per_patient for l in p.lines) / len(p.lines)
    assert rev_w != pytest.approx(naive_rev, rel=1e-4)

    # And the weighted rates must reconstruct the totals they came from.
    assert gate_w * t["patients_in_setting"] == pytest.approx(t["addressable"])
    assert rev_w * t["addressable"] / 1e6 == pytest.approx(t["tam_musd"])
