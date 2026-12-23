"""Birth-year groups and population change, CDC person files. Same states 2019 and 2021-25."""
import numpy as np, pandas as pd, sys
from check_2025_drop import D, m, R
D["age"] = pd.concat([pd.read_parquet(R/f"clean/brfss_age80_{y}.parquet") for y in range(2019, 2026)], ignore_index=True).age.reindex(D.index)
s19 = set(D[D.year == 2019].state_fips); D = D[D.state_fips.isin(s19)]; print("states", D.state_fips.nunique())
if sys.argv[1] == "cohort":
    B = [(18, 20), (21, 23), (24, 26), (27, 29), (30, 34), (35, 39), (40, 44), (45, 54), (55, 64), (65, 99)]; r = []
    for lo, hi in B:
        g = D[D.age.between(lo, hi)]; q = {y: (m(g[g.year == y], "any"), m(g[g.year == y], "dpw_cap")) for y in (2019, 2021, 2025)}
        r.append((f"{lo}-{hi}", f"{2025-hi}-{2025-lo}", *(100*q[y][0][0] for y in q), 100*(q[2025][0][0]-q[2019][0][0]), 196*np.hypot(q[2025][0][1], q[2019][0][1]), 100*(q[2021][0][0]-q[2019][0][0]), 100*(q[2025][1][0]/q[2019][1][0]-1)))
    print(pd.DataFrame(r, columns="age born_if_2025 any19 any21 any25 chg19_25 moe chg19_21 dpw_pct19_25".split()).round(1).to_string(index=False))
    print("\nFollowing the same birth years: share who drink"); 
    for a, b in ((1998, 2000), (1995, 1997), (1992, 1994), (1987, 1991), (1980, 1986), (1970, 1979), (1955, 1969)):
        print(f"  born {a}-{b}:", {y: round(100*m(D[(D.year == y) & (D.year-D.age).between(a, b)], "any")[0], 1) for y in (2019, 2021, 2022, 2023, 2024, 2025)})
    # reached 21 in Mar 2020-2021 (born 1999-2000) against neighbours at same ages: excess fall at each cohort's age, relative to people 2-3 years older/younger
    f = lambda y, a: m(D[(D.year == y) & D.age.between(*a)], "any")
    x = {a: (lambda p, q: (100*(q[0]-p[0]), 100*np.hypot(p[1], q[1])))(f(2019, a), f(2025, a)) for a in ((24, 26), (28, 30), (31, 34))}
    d = x[(24, 26)][0]-np.mean([x[(28, 30)][0], x[(31, 34)][0]]); e = np.sqrt(x[(24, 26)][1]**2+(x[(28, 30)][1]**2+x[(31, 34)][1]**2)/4); print(f"  extra fall 2019-25 for those who turned 21 in 2020-22 (24-26) v 28-34: {d:+.1f} +/-{1.96*e:.1f}")
else:
    D = D[D["any"].notna()].copy(); D["r"] = D.race.map({1: 1, 2: 2, 8: 3, 4: 4}).fillna(5); D["e"] = D.educ.where(D.educ <= 4, 0); D["ab"] = pd.cut(D.age, [17, 24, 29, 34, 39, 44, 49, 54, 59, 64, 69, 74, 99]).cat.codes
    K = {"age": ["ab"], "race/ethnicity": ["r"], "education": ["e"], "age, sex, race, education together": ["ab", "sex", "r", "e"]}
    for a in (2019, 2021):
        A, Z = D[D.year == a], D[D.year == 2025]; tot = {c: m(Z, c)[0]-m(A, c)[0] for c in ("any", "dpw_cap")}; print(f"\n{a}-2025 total: any {100*tot['any']:+.2f} points, drinks/wk {tot['dpw_cap']:+.3f} on {m(A,'dpw_cap')[0]:.2f}")
        for n, k in K.items():
            o = []
            for c in ("any", "dpw_cap"):
                A1, Z1 = A[A[c].notna()], Z[Z[c].notna()]; p, q = A1.groupby(k).wt.sum()/A1.wt.sum(), Z1.groupby(k).wt.sum()/Z1.wt.sum(); ma = A1.assign(v=A1.wt*A1[c]).groupby(k).v.sum()/A1.groupby(k).wt.sum(); mz = Z1.assign(v=Z1.wt*Z1[c]).groupby(k).v.sum()/Z1.groupby(k).wt.sum()
                t = pd.concat([p, q, ma, mz], axis=1, keys=["p", "q", "a", "z"]); t[["p", "q"]] = t[["p", "q"]].fillna(0); t["a"] = t.a.fillna(t.z); t["z"] = t.z.fillna(t.a); o.append(((t.q-t.p)*(t.a+t.z)/2).sum())
            print(f"  change in {n}: any {100*o[0]:+.2f} points ({o[0]/tot['any']:+.0%} of total), drinks/wk {o[1]:+.3f} ({o[1]/tot['dpw_cap']:+.0%})")
    print("\nshares %", pd.DataFrame({y: 100*D[D.year == y].groupby("r").wt.sum()/D[D.year == y].wt.sum() for y in (2019, 2021, 2025)}).round(1).to_dict())
