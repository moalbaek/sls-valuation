"""Download WT1 and decoded sample annotations from the public UCSC Xena Toil hub.

Run from a working directory, then run responder_gate.py and toil_ratios.py there.
The server returns the expression matrix sample IDs and their WT1 values together.
"""
import csv
import gzip
import io
import json
import math
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

HUB = "https://toil.xenahubs.net"
EXPR = "TcgaTargetGtex_RSEM_Hugo_norm_count"
PHEN = "TcgaTargetGTEX_phenotype.txt"
fields = ["primary disease or tissue", "_sample_type", "_study"]

# Xena's datasetSamples query and a one-gene fetch using the same sample order.
query = f"""(let [samples (map :value (query {{
    :select [:value] :from [:dataset]
    :join [:field [:= :dataset.id :dataset_id] :code [:= :field.id :field_id]]
    :where [:and [:= :dataset.name "{EXPR}"] [:= :field.name "sampleID"]]
}}))] [samples (fetch [{{:table "{EXPR}" :columns ["WT1"] :samples samples}}])])"""
with urlopen(f"{HUB}/data/{quote(query, safe='')}", timeout=90) as response:
    samples, (values,) = json.load(response)
if len(values) != len(samples) or len(set(samples)) != len(samples):
    raise ValueError("Unexpected sample IDs or WT1 row length")

with urlopen(f"{HUB}/download/{PHEN}.gz", timeout=90) as response:
    with gzip.GzipFile(fileobj=response) as gz:
        annotations = {
            row["sample"]: {f: row[f] for f in fields}
            for row in csv.DictReader(io.TextIOWrapper(gz, encoding="latin-1"), delimiter="\t")
        }



def as_number(v):
    """WT1 value as a float, or None if missing, non-numeric or NaN."""
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(x) else x


numeric = {s: as_number(v) for s, v in zip(samples, values) if s in annotations}
expr = {s: x for s, x in numeric.items() if x is not None}
meta = {s: annotations[s] for s in expr}
Path("toil_wt1_raw.json").write_text(json.dumps({"expr": expr, "meta": meta, "fields": fields,
                                                  "phenotype_encoding": "text"}))
print(f"Wrote {len(expr):,} annotated WT1 measurements")
