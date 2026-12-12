"""WT1 in tumour and normal on ONE pipeline (UCSC Xena TOIL: TCGA + GTEx reprocessed identically)."""
import json, numpy as np, xenaPython as xena
HUB = "https://toil.xenahubs.net"
EXPR = "TcgaTargetGtex_RSEM_Hugo_norm_count"   # log2(norm_count+1)
PHEN = "TcgaTargetGTEX_phenotype.txt"

samples = xena.dataset_samples(HUB, EXPR, None)
print(f"samples in TOIL expression matrix: {len(samples):,}")

vals = {}
CH = 4000
for i in range(0, len(samples), CH):
    chunk = samples[i:i+CH]
    r = xena.dataset_probe_values(HUB, EXPR, chunk, ["WT1"])[1][0]
    for s, v in zip(chunk, r):
        try: f = float(v)
        except (TypeError, ValueError): continue
        if not np.isnan(f): vals[s] = f
    print(f"  fetched {min(i+CH,len(samples)):,}/{len(samples):,}", flush=True)
print(f"WT1 values: {len(vals):,}")

fields = xena.dataset_field_examples(HUB, PHEN, 50)
print("phenotype fields:", fields)
want = [f for f in fields if any(k in f.lower() for k in
        ("sample_type","primary_site","study","primary disease","detailed_category"))]
print("using:", want)
ph = xena.dataset_fetch(HUB, PHEN, list(vals), want)
meta = {s: dict(zip(want, col)) for s, col in zip(list(vals), zip(*ph))}
json.dump({"expr": vals, "meta": meta, "fields": want}, open("toil_wt1_raw.json", "w"))
print("wrote toil_wt1_raw.json")
