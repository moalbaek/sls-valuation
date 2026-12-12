"""Revenue per patient when GPS is dosed until relapse, on the real REGAL schedule.

The flat one-year price in the model was wrong twice over. Treatment continues until
relapse, not for a fixed year, so long remitters keep paying. But the schedule TAPERS
steeply, so year two and beyond cost far less than year one.

Schedule, from the REGAL protocol (NCT04229979):
  induction      weeks 0,2,4,6,8,10                 6 doses
  early booster  weeks 14,18,22,26,30,34            6 doses
  late booster   weeks 40,46,52                     3 doses
  year 2         every 2 months                     5 doses
  year 3 onward  every 3 months                     4 doses / year
"""
import numpy as np
import pandas as pd

W = 12.0 / 52.0  # weeks to months

dose_months = []
dose_months += [w * W for w in (0, 2, 4, 6, 8, 10)]
dose_months += [w * W for w in (14, 18, 22, 26, 30, 34)]
dose_months += [w * W for w in (40, 46, 52)]
dose_months += [14, 16, 18, 20, 22]                       # year 2, every 2 months
dose_months += list(np.arange(24, 120.1, 3))              # year 3 to 10, every 3 months
dose_months = sorted(dose_months)

Y1 = sum(1 for m in dose_months if m < 12)
Y2 = sum(1 for m in dose_months if 12 <= m < 24)
Y3 = sum(1 for m in dose_months if 24 <= m < 36)
print(f"doses: year 1 = {Y1}, year 2 = {Y2}, year 3 = {Y3}, total modelled = {len(dose_months)}")

ANNUAL = 175_000                 # the model's price anchor, taken as the year-one cost
PER_DOSE = ANNUAL / Y1
print(f"implied price per dose at a {ANNUAL:,} year-one cost: ${PER_DOSE:,.0f}\n")


def expected(median_lfs_months, cap_years=10):
    """Expected doses and revenue under exponential relapse-free survival."""
    lam = np.log(2) / median_lfs_months
    doses = sum(np.exp(-lam * m) for m in dose_months if m <= cap_years * 12)
    return doses, doses * PER_DOSE


print(f"{'median LFS (mo)':>16s} {'exp. doses':>11s} {'revenue/patient':>17s} {'vs flat 1yr':>12s}")
print("-" * 60)
rows = []
for med in (8, 10, 12, 14, 16, 18, 24, 30):
    dn, rev = expected(med)
    rows.append(dict(median_lfs=med, doses=round(dn, 1), revenue=round(rev),
                     multiple=round(rev / ANNUAL, 2)))
    print(f"{med:16d} {dn:11.1f} {rev:17,.0f} {rev/ANNUAL:11.2f}x")

pd.DataFrame(rows).to_csv("duration_revenue.csv", index=False)
print("\nREGAL median OS was 24.0 months. Relapse-free survival is shorter than overall")
print("survival and REGAL has not published it. The phase 2 AML trial reported median")
print("disease-free survival of 16.9 months from CR1, which is a better-prognosis setting")
print("than CR2, so 12-16 months is the defensible range for CR2.")
dn, rev = expected(14)
print(f"\nAt a 14-month median: {dn:.1f} doses, ${rev:,.0f} per patient, {rev/ANNUAL:.2f}x the flat assumption.")
