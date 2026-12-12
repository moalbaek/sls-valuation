"""Tumour:normal WT1 differential in the BIOMARKER-SELECTED subset, not at the median.

The median differential answers 'what does a typical tumour look like'. For a trial that
enrols only WT1-high patients, that is the wrong question: the relevant differential is the
one in the enrolled population, and its floor is set by the gate itself.
"""
import json, numpy as np, pandas as pd

raw = json.load(open("wt1_tcga_raw.json"))
norm = json.load(open("wt1_normal_tissue.json"))
AML = float(np.median(np.array(raw["laml_tcga_pan_can_atlas_2018"]["values"], float)))

ORIGIN = {"laml":"bone marrow","meso":"adipose tissue","ov":"ovary","ucec":"endometrium 1",
          "ucs":"endometrium 1","sarc":"adipose tissue","kirc":"kidney","brca":"breast",
          "tgct":"testis","paad":"pancreas"}
LAB = {"laml":"AML","meso":"Mesothelioma","ov":"Ovarian serous","ucec":"Endometrial",
       "ucs":"Uterine carcinosarcoma","sarc":"Soft tissue sarcoma","kirc":"Kidney clear cell",
       "brca":"Breast","tgct":"Testicular","paad":"Pancreatic"}
FLOOR = 0.05   # nTPM stand-in for a normal tissue reading of 0.0

rows = []
for k, tis in ORIGIN.items():
    v = np.array(raw[k + "_tcga_pan_can_atlas_2018"]["values"], float)
    n = norm.get(tis, np.nan)
    nd = max(n, FLOOR)
    sel = v[v >= AML]
    rows.append(dict(
        indication=LAB[k], normal_nTPM=n, pct_selected=100*len(sel)/len(v), n_selected=len(sel),
        median_all=np.median(v), median_selected=np.median(sel) if len(sel) else np.nan,
        ratio_median_all=np.median(v)/nd,
        ratio_selected=(np.median(sel)/nd) if len(sel) else np.nan,
        ratio_floor=AML/nd))
df = pd.DataFrame(rows)

meso = df.loc[df.indication == "Mesothelioma", "ratio_selected"].iloc[0]
df["vs_meso"] = df.ratio_selected / meso
df = df.sort_values("ratio_selected", ascending=False)

pd.set_option("display.width", 230)
out = df[["indication","normal_nTPM","pct_selected","median_all","median_selected",
          "ratio_median_all","ratio_selected","ratio_floor","vs_meso"]].copy()
out.columns = ["indication","normal nTPM","% selected","median all","median selected",
               "ratio at median","ratio SELECTED","floor ratio (gate pt)","x vs meso"]
print(f"Gate = AML median WT1 = {AML:.0f} RSEM\n")
print(out.to_string(index=False, float_format=lambda x: f"{x:,.1f}"))
print(f"\nMesothelioma is the empirical anchor: GPS has Ph2 data there against normal")
print(f"mesothelium at 14.9 nTPM, so its selected ratio ({meso:,.0f}x) is a differential")
print("GPS has actually been tested against. 'x vs meso' >= 1 is in proven territory.")
print("\nUNITS: tumour = TCGA RSEM, normal = HPA nTPM. A constant pipeline factor cancels")
print("when ratios are compared to each other, so the ORDERING and the 'x vs meso' column")
print("are sound; the absolute multiples are not.")
df.to_csv("selected_subset_ratios.csv", index=False)
