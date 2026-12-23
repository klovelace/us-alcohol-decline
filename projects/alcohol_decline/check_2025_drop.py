"""Is the 2024->2025 fall in drinking real or a survey artefact? Same states in every year. Weighted; SEs linearised, ignoring strata."""
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[2] / "data/alcohol_decline"
D = pd.concat([pd.read_parquet(R / f"clean/brfss_person_{y}.parquet") for y in range(2019, 2026)], ignore_index=True)
D = D[D.state_fips <= 56]; s = D.groupby("state_fips").year.agg(lambda x: set(x)); keep = s[s.map(lambda x: {2021, 2022, 2023, 2024, 2025} <= x)].index
D = D[D.state_fips.isin(keep)].copy(); print("states in all of 2021-25:", len(keep))
ok = D.drnkany.isin([1, 2]); D["any"] = np.where(ok, D.drnkany == 1, np.nan); D["alc_missing"] = (~ok).astype(float)
for n, c, yes in (("bin", "binge", 2), ("hvy", "heavy", 2), ("exer", "totinda", 1), ("smk", "smoke", 2)): D[n] = np.where(D[c].isin([1, 2]), D[c] == yes, np.nan)
D["obese"] = np.where(D.bmi.notna(), D.bmi >= 3000, np.nan)
D["dpw"] = np.where(D.drnkwk < 99900, D.drnkwk / 100, np.nan); D["dpw_cap"] = D.dpw.clip(upper=70); D["dpw_drinkers"] = np.where(D["any"] == 1, D.dpw_cap, np.nan)
a = D.alcday; D["days"] = np.select([a.between(101, 107), a.between(201, 230), a == 888], [(a - 100) * 30 / 7, a - 200, 0], np.nan); D["days_drinkers"] = D.days.where(D.days > 0); D["per_occ"] = D.avedrnk.where(D.avedrnk <= 76).where(D["any"] == 1)
def m(d, c):
    d = d[d[c].notna()]; w = d.wt; mu = (w * d[c]).sum() / w.sum(); return mu, np.sqrt((w**2 * (d[c] - mu)**2).sum()) / w.sum()
V = ["any", "bin", "hvy", "alc_missing", "exer", "smk", "obese"]
if __name__ == "__main__":
    print("\n1) Rates by survey year (%)"); print(pd.DataFrame({y: {v: 100 * m(g, v)[0] for v in V} for y, g in D.groupby("year")}).round(2).to_string())
    print("\n2) Amounts"); print(pd.DataFrame({y: {v: m(g, v)[0] for v in ("dpw", "dpw_cap", "dpw_drinkers", "days_drinkers", "per_occ")} for y, g in D.groupby("year")}).round(3).to_string())
    print("\n3) Any drink by interview quarter within survey year (%)"); D["q"] = (D.month + 2) // 3; same = D[D.iyear == D.year]
    print(pd.DataFrame({y: {q: 100 * m(h, "any")[0] for q, h in g.groupby("q")} for y, g in same.groupby("year")}).round(2).to_string())
    print("\n   share of interviews taken the calendar year after:", {y: round(100 * (g.iyear > y).mean(), 1) for y, g in D.groupby("year")})
    print("\n4) Same calendar months, two questionnaires: state-by-month matched"); out = []
    for y in (2021, 2022, 2023, 2024):
        A = D[(D.year == y) & (D.iyear == y + 1)]; B = D[(D.year == y + 1) & (D.iyear == y + 1)]; r = []
        for k, x in A.groupby(["state_fips", "month"]):
            z = B[(B.state_fips == k[0]) & (B.month == k[1])]
            if len(x) >= 100 and len(z) >= 100: (p, e), (q, f) = m(x, "any"), m(z, "any"); r.append((k[0], len(x), 100 * (q - p), 1e4 * (e*e + f*f)))
        if r:
            r = np.array(r); w = 1 / r[:, 3]; print(f"   survey {y}->{y+1}: {len(r)} cells, {len(set(r[:,0]))} states, old-form n={int(r[:,1].sum())}: new minus old {np.sum(w*r[:,2])/w.sum():+.2f} (se {w.sum()**-.5:.2f})")
    print("\n5) Year-to-year change by group, any drink (points)"); D["agegrp"] = D.ageg; 
    for c in ("sex", "educ", "ageg"): print(c, {k: [round(100 * (m(h[h.year == y], "any")[0] - m(h[h.year == y-1], "any")[0]), 1) for y in range(2022, 2026)] for k, h in D[D[c] < 9].groupby(c)})
