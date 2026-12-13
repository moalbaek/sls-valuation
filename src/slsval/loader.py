"""Read assets and indications from YAML so the numbers live in data, not in code."""
from __future__ import annotations

from pathlib import Path

import yaml

from .dosing import DosingSchedule, continuous_schedule, gps_schedule
from .duration import CureFraction, Exponential, Survival
from .gating import Gate, NoGate, PercentileGate, PrevalenceGate
from .model import Competition, Indication, Scenario

DATA = Path(__file__).resolve().parents[2] / "data"


def _survival(spec: dict) -> Survival:
    kind = spec["kind"]
    if kind == "exponential":
        if "landmark" in spec:
            lm = spec["landmark"]
            return Exponential.from_landmark(lm["surviving_fraction"], lm["at_months"])
        return Exponential(median_months=spec["median_months"])
    if kind == "cure_fraction":
        if "incidence" in spec:
            inc = spec["incidence"]
            return CureFraction.from_incidence(
                inc["ever_relapse"], inc["relapsed_by"], inc["by_months"])
        return CureFraction(cured=spec["cured"], median_months=spec["median_months"])
    raise ValueError(f"unknown survival kind: {kind}")


def _schedule(spec: dict) -> DosingSchedule:
    kind = spec["kind"]
    if kind == "gps":
        return gps_schedule(year_one_price=spec["year_one_price"],
                            horizon_years=spec.get("horizon_years", 10))
    if kind == "continuous":
        return continuous_schedule(
            name=spec.get("name", "asset"), per_month=spec["per_month"],
            price_per_dose=spec["price_per_dose"],
            horizon_years=spec.get("horizon_years", 10), note=spec.get("note", ""))
    raise ValueError(f"unknown schedule kind: {kind}")


def _gate(spec: dict, responder_rate: float | None) -> Gate:
    kind = spec["kind"]
    if kind == "percentile":
        rate = responder_rate if responder_rate is not None else spec["responder_rate"]
        return PercentileGate(lookup_path=DATA / "reference" / spec["lookup"],
                              responder_rate=rate,
                              reference=spec.get("reference", "AML"))
    if kind == "prevalence":
        return PrevalenceGate(prevalence=spec["prevalence"],
                              marker=spec.get("marker", "biomarker"))
    if kind == "none":
        return NoGate()
    raise ValueError(f"unknown gate kind: {kind}")


def load_scenario(asset: str, responder_rate: float | None = None,
                  **overrides) -> Scenario:
    spec = yaml.safe_load((DATA / "assets" / f"{asset}.yaml").read_text(encoding="utf-8"))
    kwargs = dict(
        asset=spec["name"],
        schedule=_schedule(spec["schedule"]),
        cr2_eligible_share=spec.get("cr2_eligible_share", 1.0),
        gate=_gate(spec["gate"], responder_rate),
        intolerance_share=spec.get("intolerance_share", 0.15),
    )
    kwargs.update(overrides)
    return Scenario(**kwargs)


def load_indications(asset: str) -> list[Indication]:
    raw = yaml.safe_load(
        (DATA / "indications" / f"{asset}.yaml").read_text(encoding="utf-8"))
    out = []
    for item in raw["indications"]:
        out.append(Indication(
            key=item["key"],
            label=item["label"],
            setting=item["setting"],
            incidence=item["incidence"],
            share_reaching_setting=item["share_reaching_setting"],
            survival=_survival(item["survival"]),
            cap_years=item.get("cap_years"),
            competition=Competition(item["competition"]),
            current_soc=item.get("current_soc", ""),
            benchmark=item.get("benchmark", ""),
            escape_discount=item.get("escape_discount", 0.0),
            confidence=item.get("confidence", "unrated"),
            apply_cr2_eligibility=item.get("apply_cr2_eligibility", False),
            notes=item.get("notes", ""),
        ))
    return out
