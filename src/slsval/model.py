"""The indication funnel and the TAM engine.

The chain is the same for every asset:

    incidence -> share reaching the low-burden setting -> biomarker gate
              -> revenue per patient (schedule x duration) -> TAM
              -> antigen-escape discount -> competitive carve-out -> uncontested TAM

Only the gate, the schedule and the discounts differ between GPS and SLS009, which is why
they are injected rather than hard-coded.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Sequence

from .dosing import DosingSchedule
from .duration import CureFraction, Exponential, Survival, expected_doses
from .gating import Gate


class Competition(str, Enum):
    OPEN = "open"
    PARTLY_OCCUPIED = "partly occupied"
    OCCUPIED = "occupied"
    CROWDED = "crowded"

    @property
    def is_open(self) -> bool:
        return self is Competition.OPEN


@dataclass
class Indication:
    """One disease in one treatment setting."""

    key: str                      # must match the biomarker gate's vocabulary
    label: str
    setting: str
    incidence: dict[str, int]     # region -> annual cases
    share_reaching_setting: float
    survival: Survival
    cap_years: float | None
    competition: Competition
    current_soc: str = ""
    benchmark: str = ""
    escape_discount: float = 0.0  # antigen presentation loss, vaccine-relevant
    confidence: str = "unrated"
    notes: str = ""
    apply_cr2_eligibility: bool = False

    @property
    def total_incidence(self) -> int:
        return sum(self.incidence.values())

    @property
    def patients_in_setting(self) -> float:
        return self.total_incidence * self.share_reaching_setting


@dataclass
class Scenario:
    """Everything the engine needs that is not the indication itself."""

    asset: str
    schedule: DosingSchedule
    gate: Gate
    intolerance_share: float = 0.15   # of an occupied setting, cannot take the incumbent
    apply_escape_discount: bool = True
    override_cap_years: float | None = None
    ignore_caps: bool = False
    cr2_eligible_share: float = 1.0

    def __post_init__(self) -> None:
        for name in ("cr2_eligible_share", "intolerance_share"):
            if not 0 <= getattr(self, name) <= 1:
                raise ValueError(f"{name} must be between 0 and 1")


@dataclass
class Line:
    """Computed result for one indication."""

    indication: Indication
    gate_share: float
    patients_in_setting: float
    addressable: float
    doses: float
    revenue_per_patient: float
    tam: float
    tam_after_escape: float
    uncontested: float
    effective_cap_years: float | None
    effective_escape_discount: float
    eligibility_factor: float = 1.0

    def as_row(self) -> dict:
        i = self.indication
        return {
            "indication": i.label,
            "setting": i.setting,
            "incidence": i.total_incidence,
            "share_reaching_setting": round(i.share_reaching_setting, 4),
            "eligibility_factor": round(self.eligibility_factor, 4),
            "patients_in_setting": round(self.patients_in_setting),
            "gate_share": round(self.gate_share, 4),
            "addressable": round(self.addressable),
            "doses": round(self.doses, 1),
            "revenue_per_patient": round(self.revenue_per_patient),
            "tam_musd": round(self.tam / 1e6, 1),
            "tam_after_escape_musd": round(self.tam_after_escape / 1e6, 1),
            "uncontested_musd": round(self.uncontested / 1e6, 1),
            "competition": i.competition.value,
            "cap_years": self.effective_cap_years,
            "escape_discount": self.effective_escape_discount,
            "confidence": i.confidence,
        }


def evaluate(indication: Indication, scenario: Scenario) -> Line:
    cap = indication.cap_years
    if scenario.ignore_caps:
        cap = None
    elif scenario.override_cap_years is not None:
        cap = scenario.override_cap_years

    doses = expected_doses(scenario.schedule.dose_months, indication.survival, cap)
    rev = doses * scenario.schedule.price_per_dose

    gate_share = scenario.gate.share(indication.key)
    eligibility = scenario.cr2_eligible_share if indication.apply_cr2_eligibility else 1.0
    patients = indication.patients_in_setting * eligibility
    addressable = patients * gate_share
    tam = addressable * rev

    escape = indication.escape_discount if scenario.apply_escape_discount else 0.0
    after_escape = tam * (1 - escape)

    uncontested = (after_escape if indication.competition.is_open
                   else after_escape * scenario.intolerance_share)

    return Line(indication=indication, gate_share=gate_share,
                patients_in_setting=patients, addressable=addressable,
                doses=doses, revenue_per_patient=rev, tam=tam,
                tam_after_escape=after_escape, uncontested=uncontested,
                effective_cap_years=cap, effective_escape_discount=escape,
                eligibility_factor=eligibility)


@dataclass
class Portfolio:
    """An asset evaluated across its indications."""

    scenario: Scenario
    indications: list[Indication]

    @property
    def lines(self) -> list[Line]:
        return [evaluate(i, self.scenario) for i in self.indications]

    def totals(self) -> dict[str, float]:
        ls = self.lines
        return {
            "patients_in_setting": sum(l.patients_in_setting for l in ls),
            "addressable": sum(l.addressable for l in ls),
            "tam_musd": sum(l.tam for l in ls) / 1e6,
            "tam_after_escape_musd": sum(l.tam_after_escape for l in ls) / 1e6,
            "uncontested_musd": sum(l.uncontested for l in ls) / 1e6,
        }
