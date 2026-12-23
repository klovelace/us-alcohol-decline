"""Do weighted state rates from the person files reproduce CDC's own published state rates?"""
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[2] / "data/alcohol_decline"; p = pd.read_csv(R / "clean/state_year_panel.csv"); F = dict(zip([1,2,4,5,6,8,9,10,11,12,13,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,44,45,46,47,48,49,50,51,53,54,55,56], sorted(p.state.unique(), key=lambda s: ["AL","AK","AZ","AR","CA","CO","CT","DE","DC","FL","GA","HI","ID","IL","IN","IA","KS","KY","LA","ME","MD","MA","MI","MN","MS","MO","MT","NE","NV","NH","NJ","NM","NY","NC","ND","OH","OK","OR","PA","RI","SC","SD","TN","TX","UT","VT","VA","WA","WV","WI","WY"].index(s))))
for y in range(2019, 2026):
    d = pd.read_parquet(R / f"clean/brfss_person_{y}.parquet"); d["state"] = d.state_fips.map(F); q = p[p.year == y].set_index("state"); o = []
    for c, m, yes, ok in (("drnkany", "drank30", 1, (1, 2)), ("binge", "binge", 2, (1, 2)), ("heavy", "heavy", 2, (1, 2)), ("totinda", "exercise", 1, (1, 2)), ("bmi", "obese", None, None)):
        v = d[d[c].isin(ok)] if ok else d[d.bmi.notna()]; z = (v[c] == yes) if ok else v.bmi >= 3000
        r = (z * v.wt).groupby(v.state).sum() / v.wt.groupby(v.state).sum() * 100; e = (r - q[f"brfss_{m}_pct"]).abs().dropna(); o.append(f"{m}: {len(e)} states, max gap {e.max():.2f}")
    print(y, "; ".join(o))
