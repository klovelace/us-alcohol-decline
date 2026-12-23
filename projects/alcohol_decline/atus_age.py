"""Social time by age and year (ATUS), against CDC drinking changes by age. SEs linearised from weights only (replicate weights not downloaded), so slightly too small."""
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
import numpy as np, pandas as pd
from check_2025_drop import D, m, R
s = pd.read_parquet(R / "raw/atus/sum.parquet").merge(pd.read_parquet(R / "raw/atus/act.parquet"), on="TUCASEID", validate="1:1"); assert len(s) == 258954
s = s[s.TUYEAR != 2020].rename(columns={"TUFNWGTP": "w", "TUYEAR": "year"}); s["party_any"] = 100*(s.parties > 0); s["bar_any"] = 100*(s.bar_rest > 0); s["bar_night_any"] = 100*(s.bar_rest_night > 0); s["friends_any"] = 100*(s.friends > 0); s["fr_night_any"] = 100*(s.friends_night > 0); s["soc_any"] = 100*(s.socializing > 0)
def mu(g, c): w = g.w; x = (w*g[c]).sum()/w.sum(); return x, np.sqrt((w**2*(g[c]-x)**2).sum())/w.sum()
print("CHECK 15+ socialising vs BLS (46.8, 40.8, 38.4, 34.2, 34.8):", [round(mu(s[s.year == y], "socializing")[0], 1) for y in (2003, 2015, 2019, 2021, 2025)], "| % who did (BLS-reported 38, 30):", [round(mu(s[s.year == y], "soc_any")[0], 1) for y in (2015, 2025)])
t = s[(s.year == 2025) & s.TEAGE.between(15, 24)]; t0 = s[(s.year == 2003) & s.TEAGE.between(15, 24)]; print("CHECK 15-24 (published 61, 35):", round(mu(t0, "socializing")[0], 1), round(mu(t, "socializing")[0], 1))
A = s[s.TEAGE >= 18].copy(); L = ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"]; A["age"] = pd.cut(A.TEAGE, [17, 24, 34, 44, 54, 64, 99], labels=L).astype(str); D["age"] = D.ageg.map(dict(zip(range(1, 7), L)))
A["per"] = A.year.map({2017: "17-19", 2018: "17-19", 2019: "17-19", 2021: "21-22", 2022: "21-22", 2024: "24-25", 2025: "24-25"}); V = ["socializing", "parties", "friends", "friends_night", "bar_rest", "bar_rest_night", "others_home", "alone", "party_any", "bar_any", "bar_night_any", "friends_any", "fr_night_any"]
rows = []
for a in ["18+"] + ["18-34"] + L:
    g = A if a == "18+" else A[A.TEAGE <= 34] if a == "18-34" else A[A.age == a]
    for v in V:
        q = {p: mu(g[g.per == p], v) for p in ("17-19", "21-22", "24-25")}; x, y = q["21-22"], q["24-25"]; rows.append((a, v, q["17-19"][0], x[0], y[0], y[0]-x[0], 1.96*np.hypot(x[1], y[1]), 100*(y[0]/x[0]-1), 196*np.hypot(x[1], y[1])/x[0], y[0]-q["17-19"][0], (g.per == "24-25").sum()))
T = pd.DataFrame(rows, columns="age measure m17_19 m21_22 m24_25 chg moe pct pct_moe chg_from_17_19 n".split()); T.to_csv(R / "results/atus_age.csv", index=False)
for a in ("18+", "18-34", "18-24", "25-34"): print(f"\n{a}\n", T[T.age == a].drop(columns="age").round(1).to_string(index=False))
print("\nMinutes by year, 18-34"); print(pd.DataFrame({y: {v: mu(g, v)[0] for v in ("socializing", "parties", "friends", "friends_night", "bar_rest", "bar_night_any", "alone")} for y, g in A[(A.TEAGE <= 34) & (A.year >= 2011)].groupby("year")}).round(1).to_string())
W = pd.DataFrame({v: T[(T.measure == v)].set_index("age").pct for v in ("socializing", "friends", "friends_night", "bar_rest", "bar_rest_night")}).loc[L]
b = {a: (m(g[g.year.isin([2021, 2022])], "any")[0], m(g[g.year.isin([2024, 2025])], "any")[0], m(g[g.year.isin([2021, 2022])], "dpw_cap")[0], m(g[g.year.isin([2024, 2025])], "dpw_cap")[0]) for a, g in D[D.age.notna()].groupby("age")}
W["drink_any_pts"] = [100*(b[a][1]-b[a][0]) for a in L]; W["drinks_wk_pct"] = [100*(b[a][3]/b[a][2]-1) for a in L]; print("\nChange 2021-22 to 2024-25 by age: social time % vs drinking\n", W.round(1).to_string()); print("correlation with drinks/wk change (6 ages):", W.corr().drinks_wk_pct.round(2).to_dict())
