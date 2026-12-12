"""Heteroclitic vaccines need BOTH: the analog must prime, and the patient's HLA
must also present the NATIVE epitope on the tumour, or primed T cells have
nothing to kill. Check both legs per allele."""
import json, pandas as pd, numpy as np, popcov, collections

res = pd.read_csv("class1_predictions.csv")
piv = res[res.peptide.isin(["YMFPNAPYL", "RMFPNAPYL"])].pivot_table(
    index="allele", columns="peptide", values="affinity_nM")
sets = json.load(open("hit_allele_sets.json"))
strong_ab = sets["WT1-A1, strong, A+B"]

print("=" * 86)
print("TWO-LEG TEST: analog (priming) AND native (tumour recognition), nM")
print("=" * 86)
print(f"{'allele':14s} {'analog':>9s} {'native':>9s} {'gain':>6s}   verdict")
rows = []
for a in sorted(strong_ab):
    an, na = piv.loc[a, "YMFPNAPYL"], piv.loc[a, "RMFPNAPYL"]
    native_ok = na <= 500
    verdict = "both legs OK" if native_ok else "ANALOG ONLY - primes against unpresented target"
    rows.append(dict(allele=a, analog_nM=an, native_nM=na,
                     fold_gain=na/an, native_presented=bool(native_ok)))
    print(f"{a.replace('HLA-',''):14s} {an:9.1f} {na:9.1f} {na/an:6.2f}x   {verdict}")

df = pd.DataFrame(rows)
df.to_csv("crossreactivity_check.csv", index=False)
both = set(df[df.native_presented].allele)
print(f"\nalleles passing both legs: {len(both)}/{len(strong_ab)}")

# recompute coverage on the alleles that pass BOTH legs
freqs = popcov.load_frequencies(mhc_class="I")
HEAD = ["World","Europe","United States Caucasoid","United States Black",
        "United States Asian","East Asia","West Africa","South Asia"]
maxf = collections.defaultdict(float)
for pop in HEAD:
    for locus, pairs in freqs.get(pop, {}).items():
        for a, f in pairs: maxf[a] = max(maxf[a], f)
PANEL = {a for a,f in maxf.items() if f>=0.01 and a.startswith(("HLA-A*","HLA-B*"))}
def restrict(fr, panel):
    out=collections.OrderedDict()
    for pop,loci in fr.items():
        nl=collections.OrderedDict()
        for locus,pairs in loci.items():
            k=[(a,f) for a,f in pairs if a in panel]
            if k: nl[locus]=k
        if nl: out[pop]=nl
    return out
F = restrict(freqs, PANEL)
c_all  = popcov.coverage(F, strong_ab)
c_both = popcov.coverage(F, both)
POPS = ["World","Europe","United States Caucasoid","South America",
        "United States Black","West Africa","East Africa","East Asia",
        "Southeast Asia","South Asia","United States Asian","Oceania"]
print("\n" + "=" * 86)
print("COVERAGE: analog-binding alleles vs alleles passing BOTH legs")
print("=" * 86)
print(f"  {'population':26s} {'analog binds':>13s} {'both legs':>11s} {'delta':>8s}")
out=[]
for pop in POPS:
    if pop not in F: continue
    a = c_all.get(pop,(np.nan,))[0]; b = c_both.get(pop,(np.nan,))[0]
    out.append(dict(population=pop, analog_only=round(a*100,1), both_legs=round(b*100,1)))
    print(f"  {pop:26s} {a*100:12.1f}% {b*100:10.1f}% {(b-a)*100:+7.1f}")
pd.DataFrame(out).to_csv("coverage_two_leg.csv", index=False)
