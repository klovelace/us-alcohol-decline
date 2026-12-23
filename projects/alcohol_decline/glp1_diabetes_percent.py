"""Percent-change version of glp1_diabetes_test: diabetics v others, both weighted to the 2021 diabetic mix of age, sex and education; 95% ranges by resampling states."""
import re, numpy as np, pandas as pd
src = open(__file__.replace("percent", "test"), encoding="utf-8").read(); exec(src[:src.index("O = []; y = sys.argv[1]")].replace("__file__", repr(__file__)))
d["cell"] = d.ageg*100+d.sex*10+d.educ; d = d[d.ageg.between(1, 6) & d.educ.between(1, 4) & d.dm.notna()]; st = np.sort(d.state_fips.unique()); rng = np.random.default_rng(4); yrs = [2019, 2021, 2024, 2025]; cl = np.sort(d.cell.unique())
def arr(y, e): e = e[e.year.isin(yrs)].dropna(subset=[y]).assign(wy=lambda q: q.wt*q[y]); g = e.groupby(["state_fips", "dm", "year", "cell"])[["wt", "wy"]].sum(); ix = pd.MultiIndex.from_product([st, [0., 1.], yrs, cl]); g = g.reindex(ix, fill_value=0.); return [g[c].values.reshape(len(st), 2, len(yrs), len(cl)) for c in ("wt", "wy")]
def stat(W, Y, k):
    W, Y = np.tensordot(k, W, 1), np.tensordot(k, Y, 1); s = W[1, 1]/W[1, 1].sum(); r = np.where(W > 0, Y/np.where(W > 0, W, 1), 0); L = np.log((r*s).sum(-1)); ch = lambda a, b: [L[g, yrs.index(b)]-L[g, yrs.index(a)] for g in (0, 1)]
    return np.array([v for a, b in ((2019, 2021), (2021, 2024), (2021, 2025)) for v in (*ch(a, b), ch(a, b)[1]-ch(a, b)[0])])
out = []
for y, e, lab in (("any", d, "share who drink"), ("dpw", d, "drinks per week"), ("dpw", d[d.ageg >= 4], "drinks per week, 45+")):
    W, Y = arr(y, e); p = stat(W, Y, np.ones(len(st))); B = np.array([stat(W, Y, np.bincount(rng.integers(0, len(st), len(st)), minlength=len(st))) for _ in range(1000)]); lo, hi = np.percentile(B, [2.5, 97.5], axis=0); pc = lambda v: 100*(np.exp(v)-1)
    for i, per in enumerate(("2019-21 (before)", "2021-24", "2021-25")):
        o = dict(outcome=lab, period=per, others=pc(p[3*i]), diabetics=pc(p[3*i+1]), extra=pc(p[3*i+2]), lo=pc(lo[3*i+2]), hi=pc(hi[3*i+2])); out.append(o)
t = pd.DataFrame(out); t.to_csv(R/"results/glp1_diabetes_percent.csv", index=False); print(t.round(1).to_string(index=False))
P = pd.read_csv(R/"results/glp1_size_v2.csv"); print("expected extra change if use rose 20 points more among diabetics:", {k: f"{-20*v/100:.1f}%" for k, v in P[P.period == "2021-24"].set_index("evidence").users_cut_pct.items()})
import statsmodels.formula.api as smf
c = cells("dm", "any", d[d.state_fips.isin(st[:6])]); f = fit(c); m = smf.wls("y ~ t*C(year, Treatment(2021)) + C(ageg)*C(year) + C(sex)*C(year) + C(race)*C(year) + C(educ)*C(year) + C(state_fips)*t", c, weights=c.w).fit(); print("solver check:", {k[-6:-1]: (round(v, 4), round(m.params[k], 4)) for k, v in f.params.items()})
