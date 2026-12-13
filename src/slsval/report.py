"""Turn a Portfolio into something you can read or diff."""
from __future__ import annotations

import csv
from pathlib import Path

from .model import Competition, Portfolio


def to_csv(portfolio: Portfolio, path: Path) -> Path:
    rows = [l.as_row() for l in portfolio.lines]
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return path


def _musd(x: float) -> str:
    return f"{x:,.0f}"


def to_markdown(portfolio: Portfolio, path: Path | None = None) -> str:
    sc = portfolio.scenario
    lines = sorted(portfolio.lines, key=lambda l: -l.tam_after_escape)
    t = portfolio.totals()

    cr2_line = ([f"- % of CR2 patients in expected REGAL label: {sc.cr2_eligible_share:.0%}"]
                if any(l.indication.apply_cr2_eligibility for l in lines) else [])
    out = [
        f"# {sc.asset} — addressable market",
        "",
        f"- Biomarker gate: {sc.gate.describe()}",
        *cr2_line,
        f"- Price per dose: ${sc.schedule.price_per_dose:,.0f} "
        f"({sc.schedule.doses_in_year(1)} doses in year 1, "
        f"{sc.schedule.doses_in_year(2)} in year 2, {sc.schedule.doses_in_year(3)} in year 3)",
        f"- Intolerance carve-out in non-open settings: {sc.intolerance_share:.0%}",
        f"- Antigen-escape discount applied: {sc.apply_escape_discount}",
        f"- Treatment caps ignored: {sc.ignore_caps}",
        "",
        "| Indication | Setting | In setting | Gate | Addressable | $/patient | TAM $M | After escape | Uncontested | Competition |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for l in lines:
        i = l.indication
        out.append(
            f"| {i.label} | {i.setting} | {l.patients_in_setting:,.0f} | "
            f"{l.gate_share:.1%} | {l.addressable:,.0f} | "
            f"${l.revenue_per_patient:,.0f} | {_musd(l.tam/1e6)} | "
            f"{_musd(l.tam_after_escape/1e6)} | {_musd(l.uncontested/1e6)} | "
            f"{i.competition.value} |"
        )
    # Gate and $/patient are rates, so the footer weights them by patients rather
    # than averaging the column: a plain mean would weight the smallest indication
    # the same as the largest.
    gate_w = t["addressable"] / t["patients_in_setting"] if t["patients_in_setting"] else 0.0
    rev_w = t["tam_musd"] * 1e6 / t["addressable"] if t["addressable"] else 0.0
    out.append(
        f"| **Total, {len(lines)} indications** | | **{t['patients_in_setting']:,.0f}** | "
        f"{gate_w:.1%} | **{t['addressable']:,.0f}** | ${rev_w:,.0f} | "
        f"**{_musd(t['tam_musd'])}** | **{_musd(t['tam_after_escape_musd'])}** | "
        f"**{_musd(t['uncontested_musd'])}** | |"
    )
    out += [
        "",
        "## Totals",
        "",
        f"- Patients in setting: {t['patients_in_setting']:,.0f} setting entries/yr",
        f"- Addressable after gate: {t['addressable']:,.0f}/yr",
        f"- Headline TAM: ${t['tam_musd']:,.0f}M",
        f"- After antigen-escape discount: ${t['tam_after_escape_musd']:,.0f}M",
        f"- Uncontested: ${t['uncontested_musd']:,.0f}M",
        "",
        "## Open settings only",
        "",
    ]
    open_lines = [l for l in lines if l.indication.competition.is_open]
    out.append(f"- {len(open_lines)} of {len(lines)} indications are classified as open")
    out.append(f"- Their TAM after escape discount: "
               f"${sum(l.tam_after_escape for l in open_lines)/1e6:,.0f}M")
    out += [
        "",
        "## Caveats",
        "",
        "Gross TAM values each incident treatment setting at full uptake and one assumed",
        "US-dollar price across regions. A person may reach multiple settings. These are",
        "undiscounted course values. Development risk, market access, adoption, net prices",
        "and expenses would be needed to estimate sales or equity value.",
        "",
    ]
    text = "\n".join(out)
    if path is not None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return text
