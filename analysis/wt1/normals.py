"""Normal-tissue WT1 expression from HPA (tolerance / on-target toxicity picture)."""
import json, urllib.request, urllib.parse
TISSUES = ["kidney","ovary","testis","bone_marrow","spleen","lung","heart_muscle",
           "liver","brain","skeletal_muscle","pancreas","thyroid_gland","prostate",
           "breast","colon","stomach_1","urinary_bladder","placenta","endometrium_1",
           "fallopian_tube","adipose_tissue","lymph_node","skin_1","esophagus"]
cols = ",".join("t_RNA_" + t for t in TISSUES)
q = urllib.parse.urlencode({"search": "ENSG00000184937", "format": "json",
                            "columns": "g," + cols, "compress": "no"})
with urllib.request.urlopen(f"https://www.proteinatlas.org/api/search_download.php?{q}", timeout=60) as r:
    rec = json.load(r)[0]
vals = {k.replace("Tissue RNA - ", "").replace(" [nTPM]", ""): float(v)
        for k, v in rec.items() if k != "Gene" and v not in (None, "")}
print("WT1 in NORMAL tissue (HPA consensus nTPM) - the tolerance constraint")
print("-" * 58)
for t, v in sorted(vals.items(), key=lambda x: -x[1]):
    bar = "#" * min(int(v / 2), 40)
    print(f"  {t:22s} {v:8.1f}  {bar}")
json.dump(vals, open("wt1_normal_tissue.json", "w"), indent=1)
