"""Per-indication revenue, with BOTH a relapse rate and a protocol treatment cap.

The single global duration was too crude. Two regimes exist:

  Relapse-driven (haematology maintenance, mesothelioma): dosing runs until relapse with
  no cap, as the REGAL protocol specifies, so median RFS sets the duration.

  Protocol-capped (adjuvant solid tumours): most patients never relapse, so duration is
  set by how long anyone would dose them. Class precedent caps it: abemaciclib 2 years in
  monarchE, pembrolizumab 17 cycles (~1 year) in KEYNOTE-564, niraparib 3 years in PRIMA.
  Where the cap binds, the RFS figure barely matters, which is the useful part.
"""
import numpy as np
import pandas as pd

W = 12.0 / 52.0
DOSES = sorted(
    [w * W for w in (0, 2, 4, 6, 8, 10)]
    + [w * W for w in (14, 18, 22, 26, 30, 34)]
    + [w * W for w in (40, 46, 52)]
    + [14, 16, 18, 20, 22]
    + list(np.arange(24, 120.1, 3))
)
Y1 = sum(1 for m in DOSES if m < 12)
PER_DOSE = 175_000 / Y1

CAPS = [1, 2, 3, 5, 10]


def revenue(median_rfs, cap_years):
    lam = np.log(2) / median_rfs
    n = sum(np.exp(-lam * m) for m in DOSES if m <= cap_years * 12)
    return n, n * PER_DOSE


# ---- the 2-D lookup the sheet will use
grid = []
for rfs in range(6, 61):
    row = {"median_rfs": rfs}
    for c in CAPS:
        row[f"cap{c}"] = round(revenue(rfs, c)[1])
    grid.append(row)
pd.DataFrame(grid).to_csv("revenue_grid.csv", index=False)

# ---- per-indication assignment
IND = [
    ("AML - 2nd+ remission",      12, 10, "REGAL has not published LFS. Phase 2 gave 16.9 mo DFS from CR1; CR2 is worse. QUAZAR CR1 on active drug was 10.2 mo.", "Medium"),
    ("AML - post-transplant",     18, 10, "Most post-transplant relapse occurs inside 2 years.", "Low-Medium"),
    ("AML - 1st remission",       10, 10, "QUAZAR AML-001: median RFS 10.2 mo on oral azacitidine, 4.8 on placebo. Median treatment 12 cycles.", "High"),
    ("Ovarian - serous",          14,  3, "PARP inhibitor class precedent caps maintenance at 2-3 years; PRIMA used 3.", "Medium"),
    ("Mesothelioma - pleural",    10, 10, "GPS's own MPM phase 2: median PFS 10.1 mo on the vaccine arm, 7.4 on control.", "Medium-High"),
    ("MDS - post-transplant",     18, 10, "Assumed similar to AML post-transplant. Not separately sourced.", "Low"),
    ("ALL - post-transplant",     18, 10, "Assumed similar to AML post-transplant. Not separately sourced.", "Low"),
    ("Uterine carcinosarcoma",    15,  2, "Aggressive histology with high early relapse; adjuvant cap assumed at 2 years.", "Low"),
    ("Endometrial - high risk",   36,  2, "Most high-risk endometrial patients do not relapse, so the 2-year cap binds, not the RFS.", "Medium"),
    ("Soft tissue sarcoma",       24,  2, "Roughly half relapse within 2-3 years; adjuvant cap assumed at 2 years.", "Low-Medium"),
    ("Breast - high risk",        36,  2, "monarchE dosed abemaciclib for 2 years. iDFS is long, so the cap binds.", "Medium-High"),
    ("Renal cell - clear cell",   36,  1, "KEYNOTE-564 dosed pembrolizumab for 17 cycles, about 1 year. DFS long, so the cap binds.", "Medium-High"),
]

rows = []
for name, rfs, cap, basis, conf in IND:
    n, rev = revenue(rfs, cap)
    rows.append(dict(indication=name, median_rfs=rfs, cap_years=cap,
                     doses=round(n, 1), revenue=round(rev),
                     vs_flat=round(rev / 175_000, 2), basis=basis, confidence=conf))
t = pd.DataFrame(rows)
pd.set_option("display.width", 200)
print(t[["indication", "median_rfs", "cap_years", "doses", "revenue", "vs_flat", "confidence"]]
      .to_string(index=False, float_format=lambda x: f"{x:,.2f}"))
t.to_csv("per_indication_duration.csv", index=False)
print(f"\nrange: ${t.revenue.min():,} to ${t.revenue.max():,} per patient")
print("wrote revenue_grid.csv and per_indication_duration.csv")
