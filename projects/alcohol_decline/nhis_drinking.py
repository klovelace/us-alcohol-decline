"""NHIS adults: drinking in 2020, 2022, 2024 (the only years asked). Weighted; SEs use strata and PSUs. Also CDC BRFSS over the same years."""
import sys, zipfile
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[2]/"data/alcohol_decline"; F = []
for y in (2020, 2022, 2024):
    z = zipfile.ZipFile(R/f"raw/nhis/{y}/adult{y%100}csv.zip"); n = [i for i in z.namelist() if i.lower().endswith(".csv")][0]
    d = pd.read_csv(z.open(n), usecols=lambda c: c in {"PPSU", "PSTRAT", "WTFA_A", "AGEP_A", "SEX_A", "DRKSTAT_A", "DRKLIFE_A", "DRK12MN_A", "DRK12MWK_A", "DRKAVG12M_A", "DRKANY30D_A", "DRKBNG30D_A", "DRKHVY12M_A", "INTV_QRT"}); d["year"] = y; F.append(d)
D = pd.concat(F, ignore_index=True); D = D[D.AGEP_A <= 85]
print(D.groupby("year").DRKSTAT_A.value_counts(normalize=True, dropna=False).unstack(0).round(4).to_string()); print(D.groupby("year").DRK12MN_A.describe().round(1).to_string()); print(D.groupby("year").DRKAVG12M_A.describe().round(1).to_string())
D["yr"] = np.where(D.DRKSTAT_A <= 9, D.DRKSTAT_A.between(5, 9), np.nan); D["reg"] = np.where(D.DRKSTAT_A <= 8, D.DRKSTAT_A.between(6, 8), np.nan); D["heavier"] = np.where(D.DRKSTAT_A <= 8, D.DRKSTAT_A == 8, np.nan); D["never"] = np.where(D.DRKSTAT_A <= 9, D.DRKSTAT_A == 1, np.nan)
def est(d, c):
    d = d[d[c].notna()]; W = d.WTFA_A.sum(); m = (d.WTFA_A*d[c]).sum()/W; u = (d.WTFA_A*(d[c]-m)/W).groupby([d.PSTRAT, d.PPSU]).sum(); g = u.groupby(level=0); n = g.transform("size"); v = ((u-g.transform("mean"))**2*n/(n-1).clip(lower=1)).sum(); return 100*m, 100*np.sqrt(v)
print("\nNHIS %, with change 2022-24 and 95% margin")
for lab, lo, hi in (("18+", 18, 99), ("18-25", 18, 25), ("26+", 26, 99), ("18-34", 18, 34), ("35-44", 35, 44), ("45-64", 45, 64), ("65+", 65, 99)):
    for c in ("yr", "reg", "never"):
        e = {y: est(D[(D.year == y) & D.AGEP_A.between(lo, hi)], c) for y in (2020, 2022, 2024)}; print(f"{lab:6}{c:6}", " ".join(f"{e[y][0]:.1f}" for y in e), f"| 22-24 {e[2024][0]-e[2022][0]:+.1f} +/-{1.96*np.hypot(e[2024][1], e[2022][1]):.1f}")
