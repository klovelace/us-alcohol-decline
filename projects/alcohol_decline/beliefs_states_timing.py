"""Beliefs tests that need no belief microdata. (1) States by party. (2) Winter change around the 3 Jan 2025 Surgeon General advisory, against other winters and placebo outcomes. (3) Drink drop by group."""
import numpy as np, pandas as pd, statsmodels.formula.api as smf
from check_2025_drop import D, m, R
v = pd.read_csv(R / "raw/beliefs/vote24.csv").groupby("state_name")[["votes_gop", "total_votes"]].sum(); v["gop"] = 100 * v.votes_gop / v.total_votes
N = dict(zip(["Alabama","Alaska","Arizona","Arkansas","California","Colorado","Connecticut","Delaware","District of Columbia","Florida","Georgia","Hawaii","Idaho","Illinois","Indiana","Iowa","Kansas","Kentucky","Louisiana","Maine","Maryland","Massachusetts","Michigan","Minnesota","Mississippi","Missouri","Montana","Nebraska","Nevada","New Hampshire","New Jersey","New Mexico","New York","North Carolina","North Dakota","Ohio","Oklahoma","Oregon","Pennsylvania","Rhode Island","South Carolina","South Dakota","Tennessee","Texas","Utah","Vermont","Virginia","Washington","West Virginia","Wisconsin","Wyoming"], "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split()))
v.index = v.index.map(N); print("states with votes", v.gop.notna().sum(), "US Trump share", round(100*v.votes_gop.sum()/v.total_votes.sum(), 1))
p = pd.read_csv(R / "clean/state_year_panel.csv"); p["ls"] = 100*np.log(p.ethanol_gal_pc21_total)
print("\n1) Change in outcome per 10 points more Trump vote")
for o, a, b in (("brfss_drank30_pct", 2021, 2025), ("brfss_drank30_pct", 2023, 2025), ("brfss_binge_pct", 2021, 2025), ("ls", 2021, 2024), ("brfss_drank30_pct", 2015, 2019), ("brfss_obese_pct", 2021, 2025)):
    w = p.pivot(index="state", columns="year", values=o); t = pd.DataFrame({"d": w[b]-w[a], "g": v.gop/10}).dropna(); f = smf.ols("d~g", t).fit(cov_type="HC3"); print(f"  {o} {a}-{b}: {f.params['g']:+.2f} [{f.conf_int().loc['g',0]:+.2f}, {f.conf_int().loc['g',1]:+.2f}] n={len(t)}, mean {t.d.mean():+.2f}")
S = D[D.iyear == D.year].copy(); print("\n2) Winter change, Oct-Dec to Feb-Apr next year (own-form interviews), points")
for lab, g in [("all", S)] + [(f"sex {k}", S[S.sex == k]) for k in (1, 2)] + [("college", S[S.educ == 4]), ("no degree", S[S.educ <= 2]), ("18-34", S[S.ageg <= 2]), ("55+", S[S.ageg >= 5])]:
    r = {}
    for y in range(2020, 2026):
        for c in ("any", "smk", "obese"):
            (a, e), (b, f) = m(g[(g.year == y-1) & (g.month >= 10)], c), m(g[(g.year == y) & g.month.between(2, 4)], c); r.setdefault(c, []).append((100*(b-a), 100*np.hypot(e, f)))
    x = r["any"]; oth = np.array([q[0] for q in x[1:-1]]); print(f"  {lab:10s} any drink by winter 2020..2025: {[round(q[0],1) for q in x]} | 2025 minus average of 2021-24: {x[-1][0]-oth.mean():+.1f} (sampling se {np.hypot(x[-1][1], np.sqrt(sum(q[1]**2 for q in x[1:-1]))/4):.1f}; spread of other winters {oth.std(ddof=1):.1f})" + (f" | smoking {[round(q[0],1) for q in r['smk']]} obesity {[round(q[0],1) for q in r['obese']]}" if lab == "all" else ""))
print("\n3) Change by group, points"); D["a3"] = np.select([D.ageg <= 2, D.ageg <= 4], ["18-34", "35-54"], "55+")
for a, b in ((2021, 2025), (2023, 2025), (2024, 2025)):
    print(f"  {a}-{b}", {k: f"{100*(m(g[g.year==b],'any')[0]-m(g[g.year==a],'any')[0]):+.1f}" for k, g in [*D.groupby("a3"), ("men", D[D.sex == 1]), ("women", D[D.sex == 2])]}, "| drinks/week %", {k: f"{100*(m(g[g.year==b],'dpw_cap')[0]/m(g[g.year==a],'dpw_cap')[0]-1):+.0f}" for k, g in [*D.groupby("a3"), ("men", D[D.sex == 1]), ("women", D[D.sex == 2])]})
