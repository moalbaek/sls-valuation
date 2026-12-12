"""Class I binding predictions for GPS peptides + population coverage."""
import json, itertools, sys
import numpy as np, pandas as pd
from gps_peptides import GPS_PEPTIDES, NATIVE_COMPARATORS, verify
import popcov

verify()
STRONG, WEAK = 0.5, 2.0   # affinity percentile-rank thresholds (standard)

# ---------- allele panel: every class I allele the frequency data knows, that MHCflurry supports
freqs = popcov.load_frequencies(mhc_class="I")
freq_alleles = set()
for pop, loci in freqs.items():
    for locus, pairs in loci.items():
        freq_alleles.update(a for a, f in pairs)

from mhcflurry import Class1AffinityPredictor
pred = Class1AffinityPredictor.load()
supported = set(pred.supported_alleles)
panel = sorted(freq_alleles & supported)
print(f"alleles in IEDB frequency data : {len(freq_alleles)}")
print(f"of those, MHCflurry-supported  : {len(panel)}")
missing = sorted(freq_alleles - supported)
print(f"unsupported (excluded)         : {len(missing)}"
      + (f"  e.g. {missing[:5]}" if missing else ""))

# ---------- peptide set: GPS peptides and all 8-11mers within them
def windows(seq, lo=8, hi=11):
    return {seq[i:i+n] for n in range(lo, hi+1) for i in range(len(seq)-n+1)}

origin = {}            # subpeptide -> set of source peptide names
for name, p in GPS_PEPTIDES.items():
    for w in windows(p["sequence"]) | {p["sequence"]} if len(p["sequence"]) <= 11 else windows(p["sequence"]):
        origin.setdefault(w, set()).add(name)
for name, seq in NATIVE_COMPARATORS.items():
    for w in (windows(seq) | ({seq} if len(seq) <= 11 else set())):
        origin.setdefault(w, set()).add(name)

peptides = sorted(origin)
print(f"\nunique 8-11mers to score       : {len(peptides)}")
print(f"predictions                    : {len(peptides)*len(panel):,}")

# ---------- predict
rows = []
for i, allele in enumerate(panel, 1):
    df = pred.predict_to_dataframe(peptides=peptides, allele=allele,
                                   include_percentile_ranks=True)
    df["allele"] = allele
    rows.append(df[["allele", "peptide", "prediction", "prediction_percentile"]])
    if i % 25 == 0 or i == len(panel):
        print(f"  scored {i}/{len(panel)} alleles", flush=True)
res = pd.concat(rows, ignore_index=True)
res.rename(columns={"prediction": "affinity_nM",
                    "prediction_percentile": "percentile"}, inplace=True)
res["sources"] = res["peptide"].map(lambda p: ",".join(sorted(origin[p])))
res.to_csv("class1_predictions.csv", index=False)
print(f"\nwrote class1_predictions.csv ({len(res):,} rows)")

# ---------- A: the heteroclitic claim, on the design allele
print("\n" + "=" * 72)
print("A. Does the heteroclitic substitution improve HLA-A*02:01 binding?")
print("=" * 72)
a2 = res[res.allele == "HLA-A*02:01"].set_index("peptide")
for lbl, pep in [("WT1-A1 analog   (YMFPNAPYL)", "YMFPNAPYL"),
                 ("native 126-134  (RMFPNAPYL)", "RMFPNAPYL")]:
    if pep in a2.index:
        r = a2.loc[pep]
        print(f"  {lbl}:  {r.affinity_nM:9.1f} nM   percentile {r.percentile:5.2f}%")
if "YMFPNAPYL" in a2.index and "RMFPNAPYL" in a2.index:
    fold = a2.loc["RMFPNAPYL"].affinity_nM / a2.loc["YMFPNAPYL"].affinity_nM
    print(f"\n  predicted affinity gain from R126Y: {fold:.2f}x "
          f"({'stronger' if fold > 1 else 'WEAKER'} binding for the analog)")

# ---------- B: which alleles are hit
print("\n" + "=" * 72)
print("B. Allele coverage")
print("=" * 72)
gps_only = res[~res.sources.str.contains("native")]
def hits(df, thr):
    return set(df[df.percentile <= thr].allele.unique())

designed = res[res.peptide.isin(["YMFPNAPYL", "SGQAYMFPNAPYLPSCLES"])]
sets = {
    "GPS as designed (WT1-A1 + 122A1 full-length only)": hits(designed, WEAK),
    "any 8-11mer from any GPS peptide (<=2%, generous)": hits(gps_only, WEAK),
    "any 8-11mer from any GPS peptide (<=0.5%, strict)": hits(gps_only, STRONG),
}
for lbl, s in sets.items():
    print(f"  {lbl}: {len(s)}/{len(panel)} alleles")

# ---------- C: population coverage
print("\n" + "=" * 72)
print("C. Population coverage (Hardy-Weinberg, IEDB allele frequencies)")
print("=" * 72)
show = ["World", "Europe", "North America", "South America", "East Asia",
        "Southeast Asia", "South Asia", "West Africa", "East Africa",
        "Oceania", "Denmark", "United States Caucasoid", "United States Black",
        "United States Asian"]
a2_phen = popcov.allele_phenotype_frequency(freqs, "HLA-A*02:01")

table = []
covs = {lbl: popcov.coverage(freqs, s) for lbl, s in sets.items()}
for pop in show:
    if pop not in freqs:
        continue
    row = {"population": pop, "A*02:01 carriers": a2_phen.get(pop)}
    for lbl in sets:
        row[lbl] = covs[lbl].get(pop, (None,))[0]
    table.append(row)
t = pd.DataFrame(table)
pd.set_option("display.width", 200, "display.max_columns", 20)
short = {list(sets)[0]: "as designed", list(sets)[1]: "generous <=2%",
         list(sets)[2]: "strict <=0.5%"}
t = t.rename(columns=short)
for c in t.columns[1:]:
    t[c] = (t[c] * 100).round(1)
print(t.to_string(index=False))
t.to_csv("population_coverage.csv", index=False)

json.dump({"panel_size": len(panel),
           "allele_sets": {k: sorted(v) for k, v in sets.items()},
           "a2_phenotype": a2_phen},
          open("coverage_detail.json", "w"), indent=1)
print("\nwrote population_coverage.csv, coverage_detail.json")
