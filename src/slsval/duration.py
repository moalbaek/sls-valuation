"""How long a patient stays on therapy, and therefore how much they are worth.

Two survival shapes matter, and using the wrong one is the single easiest way to get a
maintenance TAM badly wrong.

Exponential: constant hazard, everyone eventually relapses. Reasonable for settings where
the disease reliably comes back, such as AML in second remission.

Cure fraction: a share of patients never relapse and the hazard plateaus. This is the real
shape after allogeneic transplant and in adjuvant solid tumours, where roughly half the
population is cured. An exponential fitted to a landmark point understates long-run dosing
in these settings badly, because it keeps declining while reality flattens.

Both are combined with a treatment cap. The cap is usually an ECONOMIC limit rather than a
clinical one: nobody reimburses indefinite therapy in patients who are probably cured.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Protocol, Sequence


class Survival(Protocol):
    """Probability a patient is still on therapy (relapse-free) at month t."""

    def at(self, months: float) -> float: ...


@dataclass(frozen=True)
class Exponential:
    """Constant hazard. `median_months` is the median time to relapse."""

    median_months: float

    def __post_init__(self) -> None:
        if self.median_months <= 0:
            raise ValueError("median_months must be positive")

    @property
    def _lambda(self) -> float:
        return math.log(2) / self.median_months

    def at(self, months: float) -> float:
        return math.exp(-self._lambda * months)

    @classmethod
    def from_landmark(cls, surviving_fraction: float, at_months: float) -> "Exponential":
        """Fit to a published landmark, e.g. 55% relapse-free at 24 months."""
        if not 0 < surviving_fraction < 1:
            raise ValueError("surviving_fraction must be strictly between 0 and 1")
        lam = -math.log(surviving_fraction) / at_months
        return cls(median_months=math.log(2) / lam)


@dataclass(frozen=True)
class CureFraction:
    """A share never relapses; the rest relapse exponentially.

    `cured` is the long-run plateau. `median_months` is the median among relapsers only,
    which is shorter than the whole-population median and is the number to take from a
    paper reporting "most relapses occurred within N months".
    """

    cured: float
    median_months: float

    def __post_init__(self) -> None:
        if not 0 <= self.cured < 1:
            raise ValueError("cured must be in [0, 1)")
        if self.median_months <= 0:
            raise ValueError("median_months must be positive")

    def at(self, months: float) -> float:
        lam = math.log(2) / self.median_months
        return self.cured + (1 - self.cured) * math.exp(-lam * months)

    @classmethod
    def from_incidence(cls, ever_relapse: float, relapsed_by: float,
                       by_months: float) -> "CureFraction":
        """Fit from a cumulative-incidence curve.

        ever_relapse: plateau of the relapse curve, e.g. 0.41
        relapsed_by:  cumulative relapse incidence at `by_months`, e.g. 0.324 at 12 months
        """
        if not 0 < relapsed_by < ever_relapse < 1:
            raise ValueError("need 0 < relapsed_by < ever_relapse < 1")
        share_of_relapsers = relapsed_by / ever_relapse
        lam = -math.log(1 - share_of_relapsers) / by_months
        return cls(cured=1 - ever_relapse, median_months=math.log(2) / lam)


def expected_doses(schedule: Sequence[float], survival: Survival,
                   cap_years: float | None) -> float:
    """Doses actually delivered: each scheduled dose weighted by still being on therapy."""
    horizon = math.inf if cap_years is None else cap_years * 12
    return sum(survival.at(t) for t in schedule if t <= horizon)
