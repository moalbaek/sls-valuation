# Working analysis scripts

Provenance, not the build path. These scripts hit the network, are slow, and several
require packages the model itself does not need (MHCflurry, TensorFlow). The model builds
from the committed CSVs in `data/reference/`.

```
hla/        GPS peptide derivation, MHCflurry class I sweep, population coverage,
            native-vs-analog cross-reactivity check
wt1/        Xena TOIL expression pulls, tumour:normal ratios, biomarker-selected subset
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
