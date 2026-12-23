"""Did drinking fall more among marijuana users? CDC BRFSS states asking the marijuana question of nearly everyone. SEs: state-clustered where a change is compared across states, else linearised."""
import numpy as np, pandas as pd, statsmodels.formula.api as smf, sys
from check_2025_drop import D, m, R
x = pd.concat([pd.read_parquet(R/f"clean/brfss_mj_{y}.parquet") for y in range(2019, 2026)], ignore_index=True); D["mj"] = x.mj.reindex(D.index)
D["use"] = np.where(D.mj.between(1, 30), 1., np.where(D.mj == 88, 0., np.nan)); D["asked"] = D.mj.notna(); cov = D.groupby(["state_fips", "year"]).asked.mean().unstack()
print("states asking >=70% of people:", (cov >= .7).sum().to_dict())
D["ab"] = pd.cut(D.ageg, [0, 1, 2, 3, 4, 5, 6], labels=["18-24", "25-34", "35-44", "45-54", "55-64", "65+"]); T = lambda e, f: f"{100*(f[0]-e[0]):+.1f} +/-{196*np.hypot(e[1], f[1]):.1f}"
for a in (2021, 2022, 2023, 2024):
    S = cov.index[(cov[a] >= .7) & (cov[2025] >= .7)]; g = D[D.state_fips.isin(S) & D.year.isin([a, 2025]) & D.use.notna() & D["any"].notna()].copy()
    if len(S) < 5: print(a, "too few states", len(S)); continue
    print(f"\n=== {a} -> 2025, {len(S)} states, n={len(g)}")
    for lab, q in (("all adults", g), ("18-44", g[g.ageg <= 3]), ("45+", g[g.ageg >= 4])):
        A, B = q[q.year == a], q[q.year == 2025]; f = lambda d, c: m(d, c)
        print(f"{lab}: use marijuana {100*f(A,'use')[0]:.1f}->{100*f(B,'use')[0]:.1f} ({T(f(A,'use'), f(B,'use'))}) | drink: users {100*f(A[A.use==1],'any')[0]:.1f}->{100*f(B[B.use==1],'any')[0]:.1f} ({T(f(A[A.use==1],'any'), f(B[B.use==1],'any'))}); non-users {100*f(A[A.use==0],'any')[0]:.1f}->{100*f(B[B.use==0],'any')[0]:.1f} ({T(f(A[A.use==0],'any'), f(B[B.use==0],'any'))})")
        q = q.assign(mo=(q.use == 1) & (q["any"] == 0), both=(q.use == 1) & (q["any"] == 1), ao=(q.use == 0) & (q["any"] == 1), no=(q.use == 0) & (q["any"] == 0)).astype({k: float for k in ("mo", "both", "ao", "no")}); A, B = q[q.year == a], q[q.year == 2025]
        print("    ", {n: f"{100*f(A,k)[0]:.1f} {T(f(A,k), f(B,k))}" for k, n in (("mo", "marijuana only"), ("both", "both"), ("ao", "alcohol only"), ("no", "neither"))})
        # drinks/week among everyone
        print("      drinks/wk change %: users", round(100*(m(B[B.use == 1], 'dpw_cap')[0]/m(A[A.use == 1], 'dpw_cap')[0]-1), 1), "non-users", round(100*(m(B[B.use == 0], 'dpw_cap')[0]/m(A[A.use == 0], 'dpw_cap')[0]-1), 1))
    g["post"] = (g.year == 2025)*1.; g["y"] = 100*g["any"]; k = g[(g.race.notna()) & (g.educ <= 4)]; k = k.assign(w=k.wt/k.groupby("year").wt.transform("mean"))
    r = smf.wls("y ~ use*post + C(ab)*post + C(sex)*post + C(race) + C(educ) + C(state_fips)*post", k, weights=k.w).fit(cov_type="cluster", cov_kwds={"groups": k.state_fips}); ci = r.conf_int().loc["use:post"]; print(f"  extra fall among users, adjusted: {r.params['use:post']:+.1f} [{ci[0]:+.1f}, {ci[1]:+.1f}]; users v non-users level: {r.params['use']:+.1f}")
    # cells: state x age group; does more marijuana growth go with more alcohol fall?
    c = g.groupby(["state_fips", "ab", "year"], observed=True).apply(lambda d: pd.Series({"u": 100*np.average(d.use, weights=d.wt), "d": 100*np.average(d["any"], weights=d.wt), "n": len(d)}), include_groups=False).unstack("year"); z = pd.DataFrame({"du": c.u[2025]-c.u[a], "dd": c.d[2025]-c.d[a], "w": 1/(1/c.n[a]+1/c.n[2025])}).reset_index()
    f = smf.wls("dd ~ du + C(ab)", z, weights=z.w).fit(cov_type="cluster", cov_kwds={"groups": z.state_fips}); print(f"  across state-age cells: {f.params['du']:+.2f} points of drinking per point of marijuana [{f.conf_int().loc['du',0]:+.2f}, {f.conf_int().loc['du',1]:+.2f}]; same-people sampling noise pushes this up")
