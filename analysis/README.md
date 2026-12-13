# Working analysis scripts

Provenance, not the build path. These scripts hit the network, are slow, and several
require packages the model itself does not need (MHCflurry, TensorFlow). The model builds
from the committed CSVs in `data/reference/`.

```
hla/        GPS peptide derivation, MHCflurry class I sweep, population coverage,
            native-vs-analog cross-reactivity check
wt1/        Xena TOIL expression pulls, tumor:normal ratios, biomarker-selected subset
            ratios, responder-rate to percentile gate lookup
beataml/    ASXL1 / CDK9 mechanism test via cBioPortal
duration*.py, revenue_grid.csv, per_indication_duration.csv
            Earlier standalone duration and revenue-per-patient work, superseded by
            src/slsval/duration.py
```

**Outputs here are snapshots from when each script was run and some predate corrections
applied later.** `per_indication_duration.csv` still carries post-transplant AML at 18
months; the model uses a 55%-at-24-months landmark, which implies 28. See
[../docs/CORRECTIONS.md](../docs/CORRECTIONS.md). The authoritative values are in
`data/indications/gps.yaml`.

## Rebuilding the Toil reference tables

Run in an empty work directory with Python, NumPy and pandas available. The first command retrieves a single WT1 row and phenotype annotations from Xena. The other two run locally. Replace REPO with the absolute path to this checkout.

```bash
python "$REPO/analysis/wt1/toil_wt1.py"
python "$REPO/analysis/wt1/responder_gate.py"
python "$REPO/analysis/wt1/toil_ratios.py"
diff responder_gate_lookup.csv "$REPO/data/reference/wt1_gate_lookup.csv"
diff toil_tumor_normal_ratios.csv "$REPO/data/reference/wt1_tumor_normal.csv"
```

The historical `wt1/selected_ratios.py` and `wt1/selected_subset_ratios.csv` combine TCGA RSEM and HPA nTPM. Their cross-pipeline ratios are superseded. Current selected-subset ratios are in the `fold_selected` column of the Toil table.
