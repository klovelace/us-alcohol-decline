"""State x interview-month means of drinking (CDC BRFSS), adjusted for age, sex, race, education. Output results/advisory_cells.parquet"""
import numpy as np, pandas as pd
from pathlib import Path
R = Path(__file__).resolve().parents[2]/"data/alcohol_decline"
C = ["state_fips","month","iyear","wt","ageg","sex","race","educ","alcday","avedrnk","drnkany","totinda","smoke"]
d = pd.concat([pd.read_parquet(R/f"clean/brfss_person_{y}.parquet", columns=C).assign(wave=y) for y in range(2022, 2026)], ignore_index=True)
d = d[d.state_fips < 60]; k = d.groupby("state_fips").wave.nunique(); d = d[d.state_fips.isin(k[k == 4].index)].copy()
d["any"] = d.drnkany.map({1: 100., 2: 0.})
a = d.alcday; d["days"] = np.where(a.between(101, 107), (a-100)*30/7, np.where(a.between(201, 230), a-200, np.nan)); d.loc[d["any"] != 100, "days"] = np.nan
d["drinks"] = np.where(d.avedrnk.between(1, 76) & (d["any"] == 100), d.avedrnk.clip(upper=15), np.nan)
d["exercise"] = d.totinda.map({1: 100., 2: 0.}); d["smoker"] = d.smoke.map({1: 100., 2: 0.}) if d.smoke.max() == 2 or set(d.smoke.unique()) <= {1, 2, 9} else np.nan
O = []
for y in ("any", "days", "drinks", "exercise", "smoker"):
    e = d.dropna(subset=[y]); X = pd.get_dummies(pd.DataFrame({"as": e.ageg.astype(int).astype(str)+"_"+e.sex.astype(int).astype(str), "r": e.race.fillna(9).astype(int).astype(str), "e": e.educ.astype(int).astype(str)}), dtype=float).values
    w = e.wt.values; A = (X*w[:, None]).T; b = np.linalg.pinv(A@X)@(A@e[y].values); r = e[y].values-X@b+np.average(e[y], weights=w)
    c = pd.DataFrame(dict(state=e.state_fips.astype(int), year=e.iyear.astype(int), month=e.month.astype(int), w=w, wr=w*r)).groupby(["state", "year", "month"]).agg(w=("w", "sum"), wr=("wr", "sum"), n=("w", "size")).reset_index()
    c["y"] = c.wr/c.w; c["outcome"] = y; O.append(c.drop(columns="wr")); print(y, len(e), "states", c.state.nunique(), "smallest cell", c.n.min())
pd.concat(O).to_parquet(R/"results/advisory_cells.parquet")
b = d[d.wave < 2025]; b = b.assign(ba=(b.educ == 4)*1., dr=b["any"])
pd.DataFrame({"ba": b.groupby("state_fips").apply(lambda g: np.average(g.ba, weights=g.wt)*100), "drink0": b.dropna(subset=["dr"]).groupby("state_fips").apply(lambda g: np.average(g.dr, weights=g.wt)), "pop": d[d.wave == 2024].groupby("state_fips").wt.sum()}).to_csv(R/"results/advisory_state_controls.csv")
