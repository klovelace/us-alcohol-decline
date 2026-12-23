"""Sample size for the randomised information experiment: adults who drank in the past 30 days, CDC BRFSS 2024."""
import numpy as np, pandas as pd
from pathlib import Path
R = Path(__file__).resolve().parents[2]/"data/alcohol_decline"; d = pd.read_parquet(R/"clean/brfss_person_2024.parquet"); d = d[(d.drnkany == 1) & (d.drnkwk < 99000)]
a = d.alcday; d["days"] = np.where(a.between(101, 107), (a-100)*30/7, np.where(a.between(201, 230), a-200, np.nan)); d["dpw"] = (d.drnkwk/100).clip(upper=70); d = d.dropna(subset=["days"]); w = d.wt; O = []
for y in ("days", "dpw"):
    m = np.average(d[y], weights=w); s = np.average((d[y]-m)**2, weights=w)**.5; print(y, "mean", round(m, 2), "sd", round(s, 2))
    for cut in (.03, .05, .08, .10):
        for r in (.6, .75):
            n = 2*(2.8016*s/(cut*m))**2*(1-r*r); O.append(dict(outcome=y, cut_pct=100*cut, absolute=round(cut*m, 2), correlation=r, finish_per_arm=int(np.ceil(n)), recruit_per_arm_25pct_loss=int(np.ceil(n/.75)), recruit_3_arms=3*int(np.ceil(n/.75))))
o = pd.DataFrame(O); print(o.to_string()); o.to_csv(R/"results/advisory_rct_size.csv", index=False)
p = .40; print("awareness 40% to 50%, per arm:", int(np.ceil(2.8016**2*(p*(1-p)+.5*.5)/.1**2)))
