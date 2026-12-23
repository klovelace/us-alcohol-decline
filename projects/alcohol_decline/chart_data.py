"""Small summary tables behind the charts, computed from the CDC person files. Writes results/chart_*.csv; charts.py needs only these and the other small files."""
import numpy as np, pandas as pd
from check_2025_drop import D, m, R
O = R/"results"; f = lambda k: pd.concat([pd.read_parquet(R/f"clean/brfss_{k}_{y}.parquet") for y in range(2019, 2026)], ignore_index=True)
D["age"] = f("age80").age.reindex(D.index); D["cost"] = f("hardship").medcost.reindex(D.index).map({1: 1., 2: 0.}); D["dm"] = f("diab").diab.reindex(D.index).map({1: 1., 2: 0., 3: 0., 4: 0.})
S = D.groupby("state_fips").year.nunique(); H = D[D.state_fips.isin(S[S == 7].index)]; print("states with all 7 years:", H.state_fips.nunique())
B = [(18, 20), (21, 24), (25, 29), (30, 34), (35, 39), (40, 44), (45, 49), (50, 54), (55, 59), (60, 64), (65, 69), (70, 74), (75, 99)]; r = []
for a, b in B:
    q = {y: m(g, "any") for y, g in H[H.age.between(a, b)].groupby("year")}
    r += [dict(age=f"{a}+" if b == 99 else f"{a}\u2013{b}", year=y, pct=100*v[0], change=100*(v[0]-q[2019][0]), moe=196*np.hypot(v[1], q[2019][1])) for y, v in q.items()]
t = pd.DataFrame(r); t.to_csv(O/"chart_age_year.csv", index=False); print(t.pivot(index="age", columns="year", values="change").round(1).to_string()); print("typical margin", round(t[t.year == 2025].moe.mean(), 1))
g = D[D.year.isin([2021, 2025]) & D["any"].notna()].copy(); g["c"] = g.ageg*100+g.sex*10+g.educ.where(g.educ <= 4); g = g.dropna(subset=["ageg"]); o = []
def std(d, col, key, w): q = [(w[k], *m(h, col)) for k, h in d.groupby(key) if k in w.index]; z = sum(x[0] for x in q); return sum(s*x for s, x, _ in q)/z, np.sqrt(sum((s*e)**2 for s, _, e in q))/z
for c, key in (("cost", "ageg"), ("exer", "ageg"), ("obese", "ageg"), ("dm", "c")):
    d = g[g[c].notna() & g[key].notna()]; b = d[(d.year == 2021) & ((d[c] == 1) | (c != "dm"))]; w = b.groupby(key).wt.sum()/b.wt.sum()
    for k in (1, 0): A, Z = (std(d[(d[c] == k) & (d.year == y)], "any", key, w) for y in (2021, 2025)); o.append(dict(trait=c, exposed=k, start=100*A[0], end=100*Z[0], change=100*(Z[0]-A[0]), moe=196*np.hypot(A[1], Z[1]), source="CDC BRFSS 2021-25"))
o = pd.DataFrame(o); o.to_csv(O/"chart_exposed_groups.csv", index=False); print(o.round(2).to_string())
n = pd.concat([pd.read_parquet(R/"clean/nsduh_2124.parquet").assign(w=lambda q: q.ANALWT2_C1), pd.read_parquet(R/"clean/nsduh_25.parquet").assign(w=lambda q: q.ANALWT2_C)], ignore_index=True); n = n[n.AGE3 >= 4]
u = n.groupby("YEAR").apply(lambda q: 100*np.average(q.MRJMON == 1, weights=q.w), include_groups=False).rename("marijuana_past_month_pct"); u.to_csv(O/"chart_marijuana_use.csv"); print(u.round(1).to_dict())
