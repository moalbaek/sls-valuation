"""Derive the biomarker gate from the REGAL responder rate.

Logic: REGAL enrolled AML CR2 patients without selecting on WT1. If a fraction R of them
benefit, then the WT1 level at which GPS works is the (100-R)th percentile of the AML
distribution, not the median. Set the gate there and ask what share of each other
indication's tumours clear it.

By construction AML's own share equals R, which is the self-consistency check.
"""
import json
import numpy as np
import pandas as pd

d = json.load(open("toil_wt1_raw.json"))
codes = json.load(open("toil_codes.json"))
expr, meta, fields = d["expr"], d["meta"], d["fields"]


def decode(field, v):
    lv = codes.get(field)
    if lv is None or v is None:
        return v
    try:
        return lv[int(float(v))]
    except (ValueError, TypeError, IndexError):
        return None


rows = []
for s, m in meta.items():
    r = {f.strip("_"): decode(f, m.get(f)) for f in fields}
    r["wt1"] = expr[s]
    rows.append(r)
df = pd.DataFrame(rows)
DIS = "primary disease or tissue"
TUM = {"Primary Tumor", "Primary Solid Tumor",
       "Primary Blood Derived Cancer - Peripheral Blood",
       "Primary Blood Derived Cancer - Bone Marrow"}
tum = df[(df.study == "TCGA") & (df.sample_type.isin(TUM))]

FRAG = {
    "AML": "Acute Myeloid", "Ovarian serous": "Ovarian", "Mesothelioma": "Mesothelioma",
    "Endometrial": "Uterine Corpus Endometri", "Uterine carcinosarcoma": "Uterine Carcinosarcoma",
    "Soft tissue sarcoma": "Sarcoma", "Breast": "Breast Invasive",
    "Kidney clear cell": "Kidney Clear Cell", "Pancreatic": "Pancreatic",
}
vals = {k: tum[tum[DIS].fillna("").str.contains(v, case=False)].wt1.values
        for k, v in FRAG.items()}

# MDS and ALL are not in TCGA. Bridge them off AML using pooled WT1 overexpression
# prevalence from the 2026 meta-analysis (66 studies, 14,383 patients).
BRIDGE = {"MDS": 66.70 / 66.31, "ALL": 73.95 / 66.31}

RATES = list(range(40, 100))
out = []
for R in RATES:
    gate = np.percentile(vals["AML"], 100 - R)
    row = {"responder_rate": R, "gate_log2": round(float(gate), 3)}
    for k, v in vals.items():
        row[k] = round(float((v >= gate).mean()), 4)
    for k, f in BRIDGE.items():
        row[k] = round(min(row["AML"] * f, 1.0), 4)
    out.append(row)

t = pd.DataFrame(out)
pd.set_option("display.width", 240)
print("Gate = the (100 - responder rate) percentile of the AML WT1 distribution.")
print("Each column is the % of that indication's tumours clearing the gate.\n")
print(t.to_string(index=False))
t.to_csv("responder_gate_lookup.csv", index=False)
print("\nSelf-consistency: the AML column should equal responder_rate exactly.")
print("wrote responder_gate_lookup.csv")
