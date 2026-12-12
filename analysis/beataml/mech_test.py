"""Test the published ASXL1->CDK9 mechanism in primary AML (BeatAML, n=942).

Haematologica 2023 proposes that mutant ASXL1 activates the CDK9/cyclin T1 complex,
which is what alvocidib inhibits, and reports higher NOXA (PMAIP1) in ASXL1-mutant HSPC
with MCL1 unchanged. That is a testable prediction in an independent AML cohort.
"""
import json, urllib.request, numpy as np
from scipy import stats

API = "https://www.cbioportal.org/api"
STUDY = "aml_ohsu_2022"
GENES = {"CDK9": 1025, "CCNT1": 904, "MCL1": 4170, "PMAIP1": 5366, "MYC": 4609}
ASXL1 = 171023

def post(path, payload):
    req = urllib.request.Request(API + path, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)

# --- ASXL1 mutation status per sample
muts = post(f"/molecular-profiles/{STUDY}_mutations/mutations/fetch?projection=DETAILED",
            {"entrezGeneIds": [ASXL1], "sampleListId": f"{STUDY}_all"})
nonsyn = {"Missense_Mutation","Nonsense_Mutation","Frame_Shift_Del","Frame_Shift_Ins",
          "Splice_Site","In_Frame_Del","In_Frame_Ins","Translation_Start_Site","Nonstop_Mutation"}
asxl1_mut = {m["sampleId"] for m in muts if m.get("mutationType") in nonsyn}
print(f"ASXL1 mutation records: {len(muts)} | samples with a non-synonymous ASXL1 mutation: {len(asxl1_mut)}")

# --- expression
prof = f"{STUDY}_rna_seq_v2_mrna"
expr = post(f"/molecular-profiles/{prof}/molecular-data/fetch?projection=SUMMARY",
            {"entrezGeneIds": list(GENES.values()), "sampleListId": f"{STUDY}_rna_seq_mrna"})
by_gene = {}
for d in expr:
    if d.get("value") is None: continue
    by_gene.setdefault(d["entrezGeneId"], {})[d["sampleId"]] = d["value"]
ids = {v: k for k, v in GENES.items()}
samples = set.intersection(*[set(v) for v in by_gene.values()]) if by_gene else set()
mut_s = sorted(samples & asxl1_mut); wt_s = sorted(samples - asxl1_mut)
print(f"samples with expression: {len(samples)}  |  ASXL1-mut {len(mut_s)}  vs  WT {len(wt_s)}\n")

print(f"{'gene':8s} {'ASXL1-mut median':>17s} {'WT median':>11s} {'log2 diff':>10s} {'Mann-Whitney p':>15s}")
print("-" * 68)
res = {}
for eid, vals in by_gene.items():
    g = ids[eid]
    a = np.array([vals[s] for s in mut_s], float)
    b = np.array([vals[s] for s in wt_s], float)
    u = stats.mannwhitneyu(a, b, alternative="two-sided")
    res[g] = dict(mut=float(np.median(a)), wt=float(np.median(b)),
                  diff=float(np.median(a) - np.median(b)), p=float(u.pvalue), n_mut=len(a), n_wt=len(b))
    star = "  <-- significant" if u.pvalue < 0.05 else ""
    print(f"{g:8s} {np.median(a):17.3f} {np.median(b):11.3f} {np.median(a)-np.median(b):+10.3f} {u.pvalue:15.4f}{star}")

print("\nValues are log2 RNA-seq RPKM, so the difference column is a log2 fold change.")
print("Prediction under the published mechanism: CDK9 and/or CCNT1 up in ASXL1-mutant,")
print("PMAIP1 (NOXA) up, MCL1 unchanged.")
json.dump(res, open("asxl1_mechanism_beataml.json", "w"), indent=1)
