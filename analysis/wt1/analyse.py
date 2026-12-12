import json, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

raw = json.load(open("wt1_tcga_raw.json"))
normals = json.load(open("wt1_normal_tissue.json"))

# TCGA cohort -> normal tissue of origin (HPA label), for the therapeutic-window column
ORIGIN = {
 "laml":"bone marrow","meso":"adipose tissue","ov":"ovary","ucec":"endometrium 1",
 "ucs":"endometrium 1","kirc":"kidney","kirp":"kidney","kich":"kidney","tgct":"testis",
 "brca":"breast","luad":"lung","lusc":"lung","prad":"prostate","thca":"thyroid gland",
 "coadread":"colon","stad":"stomach 1","esca":"esophagus","lihc":"liver","paad":"pancreas",
 "blca":"urinary bladder","skcm":"skin 1","uvm":"skin 1","hnsc":"esophagus",
 "cesc":"endometrium 1","dlbc":"lymph node","thym":"lymph node","sarc":"adipose tissue",
 "gbm":"brain","lgg":"brain","acc":"kidney","pcpg":"kidney","chol":"liver",
}
LABEL = {
 "laml":"AML *","meso":"Mesothelioma *","ov":"Ovarian serous","ucec":"Endometrial",
 "ucs":"Uterine carcinosarcoma","kirc":"Kidney clear cell","kirp":"Kidney papillary",
 "kich":"Kidney chromophobe","tgct":"Testicular germ cell","brca":"Breast",
 "luad":"Lung adeno","lusc":"Lung squamous","prad":"Prostate","thca":"Thyroid",
 "coadread":"Colorectal","stad":"Stomach","esca":"Esophageal","lihc":"Liver",
 "paad":"Pancreatic","blca":"Bladder","skcm":"Melanoma","uvm":"Uveal melanoma",
 "hnsc":"Head & neck","cesc":"Cervical","dlbc":"DLBCL","thym":"Thymoma",
 "sarc":"Sarcoma","gbm":"Glioblastoma","lgg":"Lower-grade glioma","acc":"Adrenocortical",
 "pcpg":"Pheo/paraganglioma","chol":"Cholangiocarcinoma",
}

rows = []
for sid, d in raw.items():
    k = sid.replace("_tcga_pan_can_atlas_2018", "")
    v = np.array(d["values"], float)
    rows.append(dict(code=k, cancer=LABEL.get(k, k), n=len(v),
                     median=np.median(v), q75=np.percentile(v, 75),
                     q90=np.percentile(v, 90),
                     normal_tissue=ORIGIN.get(k, "?"),
                     normal_nTPM=normals.get(ORIGIN.get(k, ""), np.nan),
                     _v=v))
df = pd.DataFrame(rows)

# Anchor: GPS has clinical activity in AML and mesothelioma. Use the AML median as the
# bar - "is this tumour at least as WT1-high as the indication where GPS has phase 3 data?"
AML = float(df.loc[df.code == "laml", "median"].iloc[0])
MESO = float(df.loc[df.code == "meso", "median"].iloc[0])
df["pct_above_AML_median"] = df._v.map(lambda v: 100 * (v >= AML).mean())
df["pct_above_meso_median"] = df._v.map(lambda v: 100 * (v >= MESO).mean())
# therapeutic window: tumour median relative to its normal tissue of origin
df["window"] = df["median"] / df["normal_nTPM"].replace(0, 0.05)

print(f"anchor: AML median WT1 = {AML:.0f} RSEM | mesothelioma median = {MESO:.0f}")
print(f"cohorts {len(df)} | tumours {int(df.n.sum()):,}\n")

out = df.sort_values("median", ascending=False)[
    ["cancer", "n", "median", "q90", "pct_above_AML_median",
     "normal_tissue", "normal_nTPM"]]
out.columns = ["cancer", "n", "WT1 median", "WT1 p90", "% >= AML median",
               "normal tissue of origin", "normal nTPM"]
pd.set_option("display.width", 220)
print(out.to_string(index=False, float_format=lambda x: f"{x:,.1f}"))
out.to_csv("wt1_pancancer_ranking.csv", index=False)

# ---- figure: expression vs therapeutic window
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 8.5),
                               gridspec_kw={"width_ratios": [1.15, 1]})
d = df.sort_values("median")
colors = ["#c53030" if c in ("laml", "meso") else "#4a5568" for c in d.code]
ax1.barh(d.cancer, d["median"], color=colors)
ax1.axvline(AML, color="#c53030", ls="--", lw=1.2, label=f"AML median ({AML:,.0f})")
ax1.set_xscale("symlog", linthresh=10)
ax1.set_xlabel("WT1 expression, RSEM (log scale)")
ax1.set_title("WT1 in the tumour\n* = indications with GPS clinical data", fontsize=11)
ax1.legend(fontsize=8); ax1.grid(axis="x", alpha=0.3)
ax1.tick_params(labelsize=8.5)

d2 = df.dropna(subset=["normal_nTPM"]).copy()
sc = ax2.scatter(d2["normal_nTPM"].clip(lower=0.05), d2["median"].clip(lower=1),
                 s=42, c=["#c53030" if c in ("laml", "meso") else "#3182ce" for c in d2.code])
for _, r in d2.iterrows():
    if r["median"] >= AML * 0.4 or r.code in ("laml", "meso", "ov", "ucec"):
        ax2.annotate(r.cancer, (max(r.normal_nTPM, 0.05), max(r["median"], 1)),
                     fontsize=7.5, xytext=(4, 3), textcoords="offset points")
ax2.set_xscale("log"); ax2.set_yscale("log")
ax2.set_xlabel("WT1 in the NORMAL tissue of origin (nTPM) — tolerance / toxicity risk →")
ax2.set_ylabel("WT1 in the tumour (RSEM)")
ax2.axhline(AML, color="#c53030", ls="--", lw=1)
ax2.set_title("Therapeutic window\nupper-LEFT is favourable: high in tumour, absent in normal tissue",
              fontsize=11)
ax2.grid(alpha=0.3)
plt.tight_layout(); plt.savefig("wt1_pancancer_triage.png", dpi=155)
print("\nwrote wt1_pancancer_ranking.csv, wt1_pancancer_triage.png")
