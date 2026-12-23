"""Smallest effect the state test can detect, from 2022-24 data only: earlier year-to-year state changes, with exposure shuffled at random."""
import numpy as np, pandas as pd
from advisory_lib import *
rng = np.random.default_rng(1); O = []
for y in ("any", "days", "drinks"):
    for pw in (True, False):
        a = change(y, 2024, [2022, 2023], pw); b = change(y, 2023, [2022], pw); se = []
        for D in (a, b):
            for _ in range(1500):
                x = pd.Series(rng.standard_normal(len(D)), D.index); w = ctl["pop"].reindex(D.index) if pw else pd.Series(1., D.index); m = np.average(x, weights=w); x = (x-m)/np.sqrt(np.average((x-m)**2, weights=w)); se.append(fit(D, x, pw)[0])
        s = np.std(se[:1500]), np.std(se[1500:]); O.append(dict(outcome=y, weight="population" if pw else "equal", states=len(a), sd_2024=s[0], sd_2023=s[1], mde_2024=2.86*s[0], mde_2023=2.86*s[1]))
o = pd.DataFrame(O); print(o.round(3).to_string()); o.to_csv(R/"results/advisory_power.csv", index=False)
