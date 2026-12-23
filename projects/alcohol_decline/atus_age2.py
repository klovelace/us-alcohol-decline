"""Corrected ATUS check (BLS 'socialising' = conversation + parties/events) and occasion measure, by age, against drinking."""
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
import numpy as np, pandas as pd
from check_2025_drop import D, m, R
s = pd.read_parquet(R / "raw/atus/sum.parquet").merge(pd.read_parquet(R / "raw/atus/act.parquet"), on="TUCASEID", validate="1:1").rename(columns={"TUFNWGTP": "w", "TUYEAR": "year"}); s = s[s.year != 2020]
s["soc_all"] = s.socializing + s.parties; s["did"] = 100.*(s.soc_all > 0); s["occasion"] = 100.*((s.parties > 0) | (s.bar_rest_night > 0) | (s.friends_night > 0))
def mu(g, c): w = g.w; x = (w*g[c]).sum()/w.sum(); return x, np.sqrt((w**2*(g[c]-x)**2).sum())/w.sum()
b = pd.read_csv(R / "clean/socializing_minutes.csv").set_index("year")["all"]; o = pd.Series({y: mu(g, "soc_all")[0] for y, g in s.groupby("year")}); print("largest gap from BLS, any year (min):", round((o-b).abs().max(), 2), "| rounding in BLS hours allows 0.3")
y = s[s.TEAGE.between(15, 24)]; print("15-24, 2003/2025 (published 61, 35):", [round(mu(y[y.year == k], "soc_all")[0], 1) for k in (2003, 2025)], "| % who did 2015/2025 (38, 30):", [round(mu(s[s.year == k], "did")[0], 1) for k in (2015, 2025)])
P = {"2017-19": [2017, 2018, 2019], "2021-22": [2021, 2022], "2024-25": [2024, 2025]}
A = {"18-34": (18, 34, [1, 2]), "35-54": (35, 54, [3, 4]), "55+": (55, 120, [5, 6]), "all 18+": (18, 120, [1, 2, 3, 4, 5, 6])}
for a, (l, h, k) in A.items():
    g = s[s.TEAGE.between(l, h)]; print(f"\n{a}")
    for v in ("soc_all", "friends", "friends_night", "bar_rest", "occasion"):
        q = {p: mu(g[g.year.isin(ys)], v) for p, ys in P.items()}; x, z = q["2021-22"], q["2024-25"]; r = z[0]/x[0]; e = 1.96*r*np.hypot(x[1]/x[0], z[1]/z[0])
        print(f"  {v:14s}", " ".join(f"{q[p][0]:6.1f}" for p in P), f" change since 2021-22 {100*(r-1):+.0f}% [{100*(r-1-e):+.0f}, {100*(r-1+e):+.0f}]; since 2017-19 {100*(z[0]/q['2017-19'][0]-1):+.0f}%")
    d = D[D.ageg.isin(k)]; f = lambda ys, c: m(d[d.year.isin(ys)], c)[0]
    print("  DRINKING any %", [round(100*f(t, "any"), 1) for t in ([2019], [2021, 2022], [2024, 2025])], "drinks/wk", [round(f(t, "dpw_cap"), 2) for t in ([2019], [2021, 2022], [2024, 2025])])
g = s[s.TEAGE.between(18, 34)]; print("\n18-34 by period"); print(pd.DataFrame({f"{a}-{z}": {v: mu(g[g.year.between(a, z)], v)[0] for v in ("soc_all", "friends", "friends_night", "bar_rest", "occasion")} for a, z in ((2003, 2005), (2008, 2010), (2011, 2013), (2014, 2016), (2017, 2019), (2021, 2022), (2023, 2023), (2024, 2025))}).round(1).to_string())
