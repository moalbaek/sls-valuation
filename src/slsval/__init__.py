"""SLS valuation: a reusable TAM framework for SELLAS assets."""
from .dosing import DosingSchedule, continuous_schedule, gps_schedule
from .duration import CureFraction, Exponential, expected_doses
from .gating import NoGate, PercentileGate, PrevalenceGate
from .loader import load_indications, load_scenario
from .model import Competition, Indication, Line, Portfolio, Scenario, evaluate
from .report import to_csv, to_markdown

__version__ = "0.1.0"
__all__ = [
    "DosingSchedule", "continuous_schedule", "gps_schedule",
    "CureFraction", "Exponential", "expected_doses",
    "NoGate", "PercentileGate", "PrevalenceGate",
    "load_indications", "load_scenario",
    "Competition", "Indication", "Line", "Portfolio", "Scenario", "evaluate",
    "to_csv", "to_markdown",
]
