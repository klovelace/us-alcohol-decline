"""Real-world check: diabetics took up GLP-1s far more than others after 2021. Did they cut back on drinking more? CDC person files, same states, adjusted for age, sex, race, education, by year; standard errors clustered by state."""
import sys, numpy as np, pandas as pd, scipy.sparse as sp
from types import SimpleNamespace
from pathlib import Path
R = Path(__file__).resolve().parents[2]/"data/alcohol_decline"; L = []
for y in range(2019, 2026):
    d = pd.read_parquet(R/f"clean/brfss_person_{y}.parquet"); d["dq"] = pd.read_parquet(R/f"clean/brfss_diab_{y}.parquet").diab.values; L.append(d[["state_fips","year","wt","ageg","sex","race","educ","drnkany","drnkwk","binge","bmi","dq"]])
d = pd.concat(L, ignore_index=True); d["dm"] = np.where(d.dq == 1, 1., np.where(d.dq.isin([2, 3, 4]), 0., np.nan)); d["any"] = d.drnkany.map({1: 100., 2: 0.}); d["dpw"] = np.where(d.drnkwk < 99000, d.drnkwk/100, np.nan); d["dpw"] = d.dpw.clip(upper=70); d["bin"] = d.binge.map({1: 0., 2: 100.})
d["ob"] = np.where(d.bmi.between(1200, 9998), (d.bmi >= 3000)*1., np.nan); s = d.groupby("state_fips").year.nunique(); d = d[d.state_fips.isin(s[s == 7].index) & (d.state_fips < 60)]; print("states", d.state_fips.nunique(), "n", len(d))
K = ["state_fips", "year", "ageg", "sex", "race", "educ"]
def cells(t, y, e): e = e.dropna(subset=[t, y]+K); e = e.assign(wy=e.wt*e[y]); c = e.groupby(K+[t]).agg(w=("wt", "sum"), wy=("wy", "sum")).reset_index(); c["y"] = c.wy/c.w; return c.rename(columns={t: "t"})
def fit(c):
    """Weighted least squares through sparse normal equations; same model as y ~ t*year + (age, sex, race, education)*year + state*t, clustered by state."""
    one = lambda v: sp.csr_matrix(pd.get_dummies(v, dtype=float).values); yr = c.year.astype(int).astype(str); t = c.t.values; Yv = [2019, 2020, 2022, 2023, 2024, 2025]
    M = [sp.csr_matrix(np.column_stack([(c.year == a)*t for a in Yv]).astype(float))] + [one(yr+"_"+c[k].astype(int).astype(str)) for k in ("ageg", "sex", "race", "educ")] + [one(c.state_fips.astype(int).astype(str)+"_"+c.t.astype(int).astype(str))]
    X = sp.hstack(M).tocsr(); w = c.w.values/c.w.mean(); XtW = X.multiply(w[:, None]).T.tocsr(); B = np.linalg.pinv((XtW@X).toarray(), hermitian=True, rcond=1e-10); b = B@(XtW@c.y.values); u = c.y.values-X@b
    S = np.vstack([np.asarray(X[q].T@(w[q]*u[q])).ravel() for q in (np.flatnonzero(c.state_fips.values == s) for s in c.state_fips.unique())]); G = len(S); V = B@(S.T@S)@B*G/(G-1); n = [f"t:C(year, Treatment(2021))[T.{a}]" for a in Yv]
    return SimpleNamespace(params=dict(zip(n, b[:6])), bse=dict(zip(n, np.sqrt(np.diag(V))[:6])))
def run(t, y, e, lab):
    c = cells(t, y, e); lv = {(k, a): np.average(c.y[(c.t == k) & (c.year == a)], weights=c.w[(c.t == k) & (c.year == a)]) for k in (0, 1) for a in (2021, 2025)}
    f = fit(c); o = []
    for a in (2019, 2020, 2022, 2023, 2024, 2025): k = f"t:C(year, Treatment(2021))[T.{a}]"; o.append(dict(test=lab, outcome=y, year=a, extra_change=f.params[k], moe=1.96*f.bse[k]))
    print(f"\n{lab} | {y} | raw 2021->2025: group {lv[1,2021]:.2f}->{lv[1,2025]:.2f} ({100*(lv[1,2025]/lv[1,2021]-1):+.0f}%), others {lv[0,2021]:.2f}->{lv[0,2025]:.2f} ({100*(lv[0,2025]/lv[0,2021]-1):+.0f}%)"); print("  extra change v 2021:", {q["year"]: f"{q['extra_change']:+.2f}+/-{q['moe']:.2f}" for q in o}); return o, lv
O = []; y = sys.argv[1]; o, lv = run("dm", y, d, "Diabetic v not"); O += o; e, m = o[-1]["extra_change"], o[-1]["moe"]
for gap in (.10, .20, .28): print(f"   if GLP-1 use rose {100*gap:.0f} points more among diabetics: effect per user {e/gap:+.1f} ({(e-m)/gap:+.1f} to {(e+m)/gap:+.1f}), relative to {lv[1,2021]:.1f}")
if y != "bin": O += run("ob", y, d[d.dm == 0], "Obese v not, no diabetes")[0]
pd.DataFrame(O).to_csv(R/f"results/glp1_diabetes_test_{y}.csv", index=False)
