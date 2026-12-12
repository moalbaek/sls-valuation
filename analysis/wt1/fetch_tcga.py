"""WT1 expression across TCGA PanCancer Atlas cohorts via the cBioPortal API."""
import json, urllib.request, urllib.error, time

API = "https://www.cbioportal.org/api"
WT1_ENTREZ = 7490

def get(path):
    with urllib.request.urlopen(API + path, timeout=60) as r:
        return json.load(r)

def post(path, payload):
    req = urllib.request.Request(
        API + path, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)

studies = [s for s in get("/studies?projection=SUMMARY&pageSize=600")
           if s["studyId"].endswith("_tcga_pan_can_atlas_2018")]
print(f"PanCancer Atlas studies: {len(studies)}")

out = {}
for i, s in enumerate(studies, 1):
    sid = s["studyId"]
    prof = f"{sid}_rna_seq_v2_mrna"
    slist = f"{sid}_rna_seq_v2_mrna"
    try:
        data = post(f"/molecular-profiles/{prof}/molecular-data/fetch?projection=SUMMARY",
                    {"entrezGeneIds": [WT1_ENTREZ], "sampleListId": slist})
    except urllib.error.HTTPError as e:
        print(f"  [{i:2d}] {sid:42s} HTTP {e.code} - skipped")
        continue
    vals = [d["value"] for d in data if d.get("value") is not None]
    if not vals:
        print(f"  [{i:2d}] {sid:42s} no data")
        continue
    out[sid] = dict(name=s["name"], values=vals, n=len(vals))
    print(f"  [{i:2d}] {sid:42s} n={len(vals):5d}")
    time.sleep(0.15)

json.dump(out, open("wt1_tcga_raw.json", "w"))
print(f"\nwrote wt1_tcga_raw.json  ({len(out)} cohorts)")
