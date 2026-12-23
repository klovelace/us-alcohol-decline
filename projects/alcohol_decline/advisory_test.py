"""Main test and checks, following advisory_plan.md. Equal state weights (chosen by advisory_power.py on 2022-24 data)."""
import numpy as np, pandas as pd
from advisory_lib import *
E = pd.read_csv(R/"results/advisory_exposure.csv", index_col=0); x = E.z_adv_rate; O = []; PW = False; PRE = [2022, 2023, 2024]
def go(name, y, e=x, Z=None, pw=PW):
    b, se, h, n = fit(y, e, pw, Z); O.append(dict(test=name, coef=b, low=b-h, high=b+h, se=se, states=n)); print(f"{name:58s} {b:+.3f} [{b-h:+.3f}, {b+h:+.3f}] n={n}"); return b
def shuffle(y, k=5000):
    i = y.index.intersection(x.index); Y = y[i].values-y[i].mean(); v = x[i].values-x[i].mean(); r = np.random.default_rng(1); b = Y@v/(v@v); return np.mean([abs(Y@r.permutation(v)/(v@v)) >= abs(b) for _ in range(k)])
m = change("any", 2025, PRE, PW); go("PRIMARY any drink, Feb-Dec 2025 v 2022-24", m); print("   reshuffle p", shuffle(m))
c = cells[(cells.outcome == "any") & cells.month.between(2, 12) & cells.state.isin(x.index)]; nat = c.groupby("year").apply(lambda g: np.average(g.y, weights=g.w)); fall = nat[2025]-nat[PRE].mean(); print("   national", nat.round(2).to_dict(), "fall", round(fall, 2))
scale = E.adv_rate.mean()/E.adv_rate.std(); b, se, h, n = fit(m, x, PW); print(f"   mean/SD coverage {scale:.2f}; detectable effect 80% power {2.86*se:.2f} per SD, scaled to average coverage {2.86*se*scale:.2f}; estimate scaled {b*scale:+.2f} [{(b-h)*scale:+.2f}, {(b+h)*scale:+.2f}]")
for y in ("days", "drinks"): v = change(y, 2025, PRE, PW); go("secondary "+y+" among drinkers", v); print("   reshuffle p", shuffle(v))
go("placebo date Jan 2024 (2024 v 2022-23)", change("any", 2024, [2022, 2023], PW)); go("placebo date Jan 2023 (2023 v 2022)", change("any", 2023, [2022], PW))
for y in ("exercise", "smoker"): go("placebo outcome "+y, change(y, 2025, PRE, PW))
go("placebo exposure flu and other infections", m, E.z_flu_rate)
for a in ("theme_rate", "share_outlets", "rank"): go("alternative exposure "+a, m, E["z_"+a])
go("without five most exposed states", m.drop(x.nlargest(5).index, errors="ignore")); go("population weights", m, pw=True); go("baseline 2024 only", change("any", 2025, [2024], PW))
D = dev("any", list(range(2, 13)), PW).dropna(); go("state trend carried forward", D[2025]-(D[PRE].mean(axis=1)+2*(D[2024]-D[2022])/2))
v = pd.read_csv(R/"raw/beliefs/vote24.csv").groupby("state_name")[["votes_gop", "total_votes"]].sum(); import json
N = dict(zip("Alabama,Alaska,Arizona,Arkansas,California,Colorado,Connecticut,Delaware,District of Columbia,Florida,Georgia,Hawaii,Idaho,Illinois,Indiana,Iowa,Kansas,Kentucky,Louisiana,Maine,Maryland,Massachusetts,Michigan,Minnesota,Mississippi,Missouri,Montana,Nebraska,Nevada,New Hampshire,New Jersey,New Mexico,New York,North Carolina,North Dakota,Ohio,Oklahoma,Oregon,Pennsylvania,Rhode Island,South Carolina,South Dakota,Tennessee,Texas,Utah,Vermont,Virginia,Washington,West Virginia,Wisconsin,Wyoming".split(","), FIPS.values()))
Z = ctl[["ba", "drink0"]].copy(); g = 100*v.votes_gop/v.total_votes; g.index = g.index.map(N); Z["gop"] = g; print("exposure v controls", pd.concat([x, Z], axis=1).corr().z_adv_rate.round(2).to_dict()); Z = Z.dropna(); go("controls: vote, degree share, starting drinking rate", m[m.index.isin(Z.index)], x, Z)
print("half-years v 2024 second half"); H = {}
for y in PRE+[2025]:
    for k, ms in (("H1", range(2, 7)), ("H2", range(7, 13))): H[f"{y}{k}"] = dev("any", list(ms), PW)[y]
for k in H:
    if k != "2024H2": go("event "+k, (H[k]-H["2024H2"]).dropna())
pd.DataFrame(O).to_csv(R/"results/advisory_test.csv", index=False)
