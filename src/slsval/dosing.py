"""Dosing schedules, and the price that rides on them.

An asset's schedule is a list of dose times in months from treatment start. Two shapes
cover everything in this model:

Tapering, for a vaccine like GPS: frequent induction, then widening boosters. Dose count
falls steeply after year one, so "treat until relapse" does NOT mean full annual price
every year. Getting this wrong overstates late-year revenue by roughly 2x.

Continuous, for a regularly administered agent like IV SLS009: a fixed number of administrations per month
for as long as the patient is on drug.

Price is held per dose rather than per year so the two shapes stay comparable. The
convenience constructor `per_dose_from_year_one` converts a year-one price anchor, which
is how oncology pricing is usually quoted, into a per-dose figure.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Sequence

WEEKS_TO_MONTHS = 12.0 / 52.0


def weeks(*w: float) -> list[float]:
    """Dose times given in weeks, converted to months."""
    return [x * WEEKS_TO_MONTHS for x in w]


def every(interval_months: float, start: float, stop: float) -> list[float]:
    """Regular dosing from `start` up to and including `stop`."""
    out, t = [], start
    while t <= stop + 1e-9:
        out.append(round(t, 6))
        t += interval_months
    return out


@dataclass(frozen=True)
class DosingSchedule:
    """Dose times in months from start, plus the price of one dose."""

    name: str
    dose_months: Sequence[float]
    price_per_dose: float
    note: str = ""
    horizon_years: float | None = None  # modeled window; None if not set

    def __post_init__(self) -> None:
        if not self.dose_months:
            raise ValueError("schedule has no doses")
        if list(self.dose_months) != sorted(self.dose_months):
            object.__setattr__(self, "dose_months", sorted(self.dose_months))

    def doses_in_year(self, year: int) -> int:
        lo, hi = (year - 1) * 12, year * 12
        return sum(1 for t in self.dose_months if lo <= t < hi)

    @property
    def horizon_months(self) -> float:
        return max(self.dose_months)

    @classmethod
    def per_dose_from_year_one(cls, name: str, dose_months: Sequence[float],
                               year_one_price: float, note: str = "",
                               horizon_years: float | None = None) -> "DosingSchedule":
        """Derive price per dose from a quoted year-one cost."""
        y1 = sum(1 for t in dose_months if t < 12)
        if y1 == 0:
            raise ValueError("no doses in year one, cannot anchor the price")
        return cls(name=name, dose_months=sorted(dose_months),
                   price_per_dose=year_one_price / y1, note=note,
                   horizon_years=horizon_years)


def gps_schedule(year_one_price: float = 175_000, horizon_years: int = 10) -> DosingSchedule:
    """Galinpepimut-S dosing.

    The REGAL protocol (NCT04229979) specifies a fixed 15-dose course through week 52:
    induction every 2 weeks x6, early boosters every 4 weeks x6, late boosters every
    6 weeks x3. The design paper's Figure 1 shows no dosing beyond week 52, and the
    per-protocol set is "all 15 planned injections".

    Dosing beyond week 52 here -- every 2 months through year 2, then every 3 months
    until relapse within the model horizon -- is a modeling ASSUMPTION for maintenance
    revenue, not part of the published protocol. It inflates duration-weighted revenue
    in long-remission settings; the year-one taper limits the effect.
    """
    if horizon_years <= 0:
        raise ValueError("horizon_years must be positive")
    d = (
        weeks(0, 2, 4, 6, 8, 10)
        + weeks(14, 18, 22, 26, 30, 34)
        + weeks(40, 46, 52)
        + [14, 16, 18, 20, 22]
        + every(3, 24, horizon_years * 12)
    )
    return DosingSchedule.per_dose_from_year_one(
        "GPS", [t for t in d if t < horizon_years * 12], year_one_price,
        note="REGAL protocol NCT04229979; dosed until relapse, no cap",
        horizon_years=horizon_years,
    )


def continuous_schedule(name: str, per_month: float, price_per_dose: float,
                        horizon_years: int = 10, note: str = "") -> DosingSchedule:
    """A regularly administered agent. Use for SLS009 and similar.

    `per_month` is administrations per month: 8.67 for twice weekly, 4.33 for weekly,
    30.4 for daily. Price per dose should be the cost of one administration.
    """
    if per_month <= 0 or horizon_years <= 0:
        raise ValueError("per_month and horizon_years must be positive")
    interval = 1.0 / per_month
    return DosingSchedule(name=name,
                          dose_months=[t for t in every(interval, 0.0, horizon_years * 12)
                                       if t < horizon_years * 12],
                          price_per_dose=price_per_dose, note=note,
                          horizon_years=horizon_years)
