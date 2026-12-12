"""Rigorous tumour:normal WT1 differentials, both sides on the TOIL pipeline."""
import json, numpy as np, pandas as pd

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
    r["sample"] = s
    r["wt1"] = expr[s]
    rows.append(r)
df = pd.DataFrame(rows)

DIS = "primary disease or tissue"
TUMOUR_TYPES = {"Primary Tumor", "Primary Solid Tumor",
                "Primary Blood Derived Cancer - Peripheral Blood",
                "Primary Blood Derived Cancer - Bone Marrow"}
tum = df[(df.study == "TCGA") & (df.sample_type.isin(TUMOUR_TYPES))]
gtex = df[df.study == "GTEX"]
adjn = df[(df.study == "TCGA") & (df.sample_type == "Solid Tissue Normal")]
print(f"TCGA primary tumours {len(tum):,} | TCGA adjacent normals {len(adjn):,} "
      f"| GTEx normals {len(gtex):,}")

AML_MED = float(np.median(tum[tum[DIS].fillna("").str.contains("Acute Myeloid", case=False)].wt1))
print(f"AML median WT1 (the gate), log2 scale: {AML_MED:.2f}\n")

PAIRS = {
    "AML": ("Acute Myeloid", "Whole Blood"),
    "Ovarian serous": ("Ovarian", "Ovary"),
    "Mesothelioma": ("Mesothelioma", None),
    "Endometrial": ("Uterine Corpus Endometri", "Uterus"),
    "Uterine carcinosarcoma": ("Uterine Carcinosarcoma", "Uterus"),
    "Soft tissue sarcoma": ("Sarcoma", "Adipose"),
    "Breast": ("Breast Invasive", "Breast"),
    "Kidney clear cell": ("Kidney Clear Cell", "Kidney"),
    "Pancreatic": ("Pancreatic", "Pancreas"),
    "Testicular": ("Testicular Germ Cell", "Testis"),
}


def med(x):
    return float(np.median(x.wt1)) if len(x) else np.nan


out = []
for name, (tf, gf) in PAIRS.items():
    t = tum[tum[DIS].fillna("").str.contains(tf, case=False)]
    g = gtex[gtex[DIS].fillna("").str.contains(gf, case=False)] if gf else df.iloc[0:0]
    a = adjn[adjn[DIS].fillna("").str.contains(tf, case=False)]
    sel = t[t.wt1 >= AML_MED]
    out.append(dict(indication=name, n_tum=len(t), tum=med(t), n_gtex=len(g), normal=med(g),
                    n_adj=len(a), adj=med(a), n_sel=len(sel), selected=med(sel)))

r = pd.DataFrame(out)
r["fold_median"] = 2 ** (r.tum - r.normal)
r["fold_selected"] = 2 ** (r.selected - r.normal)
r["pct_selected"] = 100 * r.n_sel / r.n_tum

pd.set_option("display.width", 230)
show = r[["indication", "n_tum", "tum", "n_gtex", "normal", "fold_median", "pct_selected",
          "selected", "fold_selected", "n_adj", "adj"]]
show.columns = ["indication", "n tum", "tumour", "n norm", "normal", "fold MEDIAN",
                "% selected", "sel. median", "fold SELECTED", "n adj", "adj-norm"]
print("All expression log2(norm_count+1); one pipeline both sides. Fold = linear.\n")
print(show.to_string(index=False, float_format=lambda x: f"{x:,.2f}"))
r.to_csv("toil_tumour_normal_ratios.csv", index=False)
print("\nwrote toil_tumour_normal_ratios.csv")
