"""Staggered DiD: licensed adult-use cannabis sales -> alcohol outcomes.

Design, fixed before results were seen
--------------------------------------
Treatment year g   first calendar year with any licensed retail sales; base year g-1 is therefore fully unexposed.
Primary outcome    log ethanol gallons sold per person 21+ (fixed ABV).
Primary estimate   Callaway-Sant'Anna ATT(g,t), equal state weights, averaged over full-exposure years (event time >= 1).
Controls           states with no sales yet by year max(t, g-1). VA and DC (legal possession, no stores) are excluded.
Inference          Bayesian (exponential-weight) state-cluster bootstrap; randomization inference as a second opinion.
Secondary          beverages, time-varying ABV, BRFSS drinking measures in total and by age.
Usage: did_cannabis.py {main|robust|loo|trend|ri|share|chart}
"""
import sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore", message="invalid value|Mean of empty")
R = Path(__file__).resolve().parents[2] / "data/alcohol_decline"; OUT = R / "results"; OUT.mkdir(exist_ok=True)
P = pd.read_csv(R / "clean/state_year_panel.csv")
G = P.groupby("state").cannabis_first_retail_year.first()
ALL = [s for s in G.index if s not in ("VA", "DC")]
ES = np.arange(-6, 8)

def mat(col, states, y0, y1, log):
    Y = P[P.year.between(y0, y1)].pivot(index="state", columns="year", values=col).loc[states]
    return (np.log(Y) if log else Y).to_numpy(float) * (100 if log else 1)   # log outcomes in log points x100

def weights(S, B, seed=1):
    W = np.random.default_rng(seed).exponential(size=(B + 1, S)); W[0] = 1; return W

def cs(Y, g, years, W, X=None):
    """ATT(g,t) for each weight draw, aggregated to event time. X: state covariates (outcome regression on controls)."""
    y0 = years[0]; T = len(years); num = {e: 0 for e in ES}; den = {e: 0 for e in ES}; pn = pd_ = 0; n = {e: 0 for e in ES}
    for c in np.unique(g[np.isfinite(g)]):
        b = int(c) - 1 - y0
        if b < 0 or c > years[-1]: continue
        for t in range(T):
            e = t - b - 1
            if e == -1 or e < ES[0]: continue
            d = Y[:, t] - Y[:, b]; ok = np.isfinite(d)
            tr = (g == c) & ok; co = ~(g <= max(y0 + t, c - 1)) & (g != c) & ok     # NaN g = never treated
            if not tr.any() or co.sum() < 5: continue
            wt = W[:, tr]; wc = W[:, co]
            if X is None: cf = (wc @ d[co] / wc.sum(1))[:, None]
            else:
                Z = np.c_[np.ones(len(d)), X]; A = np.einsum("bi,ij,ik->bjk", wc, Z[co], Z[co]); r = np.einsum("bi,ij,i->bj", wc, Z[co], d[co])
                cf = np.linalg.solve(A, r[..., None])[..., 0] @ Z[tr].T
            s = (wt * (d[tr] - cf)).sum(1); w = wt.sum(1)
            if e in num: num[e] = num[e] + s; den[e] = den[e] + w; n[e] += int(tr.sum())
            if e >= 1: pn = pn + s; pd_ = pd_ + w
    ev = {e: num[e] / den[e] for e in ES if n[e]}
    return pn / pd_, ev, n

def summ(name, Y, g, years, B=1999, X=None, W=None):
    W = weights(len(g), B) if W is None else W
    a, ev, n = cs(Y, g, years, W, X); se = a[1:].std(ddof=1); lo, hi = np.percentile(a[1:], [2.5, 97.5])
    pre = [e for e in range(-5, -1) if e in ev]; V = np.array([ev[e] for e in pre]); m = V[:, 0]; C = np.cov(V[:, 1:])
    from scipy.stats import chi2, norm
    pj = chi2.sf(m @ np.linalg.pinv(C) @ m, len(m))
    return dict(spec=name, att=a[0], se=se, ci_low=lo, ci_high=hi, p=2 * norm.sf(abs(a[0] / se)), mde80=2.8 * se, pretrend_p=pj, max_pre=np.abs(m).max(),
                n_treated=int(sum((g <= years[-1] - 1) & (g > years[0])))), ev, n

def setup(states=ALL): return states, G.loc[states].to_numpy(float)
SALES = "ethanol_gal_pc21_total"
def run(name, col=SALES, log=True, states=ALL, y=(2005, 2024), g=None, X=None, B=1999):
    states, g0 = setup(states); g = g0 if g is None else g
    return summ(name, mat(col, states, *y, log), g, np.arange(y[0], y[1] + 1), B, X)

def covs(states):
    b = P[P.year.between(2011, 2013)].groupby("state")[["income_pc_real2024_usd", "pct_age_21_34", "pct_white_nh", SALES]].mean().loc[states]
    b["income_pc_real2024_usd"] = np.log(b.income_pc_real2024_usd); return ((b - b.mean()) / b.std()).to_numpy()

def main():
    jobs = [("Total alcohol sales (primary)", SALES, 1), ("Beer sales", "ethanol_gal_pc21_beer", 1), ("Wine sales", "ethanol_gal_pc21_wine", 1), ("Spirits sales", "ethanol_gal_pc21_spirits", 1),
            ("Total sales, time-varying ABV", SALES + "_varabv", 1), ("Any drink in 30 days", "brfss_drank30_pct", 0), ("Binge drinking", "brfss_binge_pct", 0), ("Heavy drinking", "brfss_heavy_pct", 0)]
    jobs += [(f"Any drink, age {a.replace('_','-')}", f"brfss_drank30_pct_{a}", 0) for a in ("18_24", "25_34", "35_44", "45_54", "55_64", "65plus")]
    rows, evs = [], []
    for n, c, l in jobs:
        r, ev, k = run(n, c, bool(l), y=(2005, 2024) if l else (2011, 2025)); r["unit"] = "% (log pts)" if l else "pct points"; rows.append(r)
        for e, v in ev.items(): evs.append(dict(outcome=n, e=e, att=v[0], lo=np.percentile(v[1:], 2.5), hi=np.percentile(v[1:], 97.5), n_states=k[e]))
    d = pd.DataFrame(rows); d.to_csv(OUT / "did_main.csv", index=False); E = pd.DataFrame(evs); E.to_csv(OUT / "did_event_study.csv", index=False)
    print(d.round(2).to_string(index=False)); print(E[E.outcome.isin(["Total alcohol sales (primary)", "Any drink in 30 days"])].round(2).to_string(index=False))

def robust():
    rows = []; ad = lambda *a, **k: rows.append(run(*a, **k)[0])
    ad("Primary")
    ad("Covariate-adjusted (income, age, race, baseline sales)", X=covs(ALL))
    jump = set(P[(P.year >= 2011) & (P.flag_sales_jump_over_8pct == 1)].state); ad("Drop states with sales jumps >8%", states=[s for s in ALL if s not in jump])
    W = "AK AZ CA CO HI ID MT NV NM OR UT WA WY".split(); ad("West only", states=[s for s in ALL if s in W]); ad("Outside the West", states=[s for s in ALL if s not in W])
    ad("Early cohorts (sales before 2020)", states=[s for s in ALL if not G[s] >= 2020]); ad("Late cohorts (2020 on)", states=[s for s in ALL if not G[s] < 2020])
    ad("Stop in 2019 (pre-pandemic)", y=(2005, 2019)); ad("Include VA and DC as controls", states=list(G.index)); ad("Drop NH, DE, NV (cross-border sales)", states=[s for s in ALL if s not in ("NH", "DE", "NV")])
    S, g = setup(); never = [s for s in ALL]
    pop = P[P.year == 2013].set_index("state").pop21_niaaa.loc[ALL].to_numpy(); w = weights(len(ALL), 1999) * pop / pop.mean()
    rows.append(summ("Population-weighted", mat(SALES, ALL, 2005, 2024, True), g, np.arange(2005, 2025), W=w)[0])
    # fake dates 4 years early, using only years before real sales
    Y = mat(SALES, ALL, 2005, 2024, True); yrs = np.arange(2005, 2025);
    for i, s in enumerate(ALL):
        if np.isfinite(g[i]): Y[i, yrs >= g[i]] = np.nan
    rows.append(summ("PLACEBO: pretend stores opened 4 years early", Y, g - 4, yrs)[0])
    for c, n in (("brfss_obese_pct", "PLACEBO outcome: obesity (pts)"), ("brfss_diabetes_pct", "PLACEBO outcome: diabetes (pts)")): ad(n, c, False, y=(2011, 2025))
    d = pd.DataFrame(rows); d.to_csv(OUT / "did_robustness.csv", index=False); print(d.round(2).to_string(index=False))
    import statsmodels.formula.api as smf
    q = P[P.state.isin(ALL) & P.year.between(2011, 2024)].copy(); q["y"] = np.log(q[SALES]) * 100; q["linc"] = np.log(q.income_pc_real2024_usd) * 100
    for n, f in (("TWFE exposure share", ""), ("  + income, unemployment, age", "+linc+unemployment_pct+pct_age_21_34+pct_age_65plus"), ("  + state trends", "+C(state):year")):
        m = smf.ols("y~cannabis_retail_share_of_year+C(state)+C(year)" + f, q).fit(cov_type="cluster", cov_kwds={"groups": q.state.astype("category").cat.codes})
        print(n, round(m.params["cannabis_retail_share_of_year"], 2), "se", round(m.bse["cannabis_retail_share_of_year"], 2))

def loo():
    lo = {s: run(s, states=[x for x in ALL if x != s], B=2)[0]["att"] for s in ALL}; lo = pd.Series(lo).sort_values(); lo.to_csv(OUT / "did_leave_one_out.csv", header=["att"])
    print("leave-one-out range", lo.iloc[[0, 1, -2, -1]].round(2).to_dict())

def trend():
    """Added after seeing the main results: is each effect just the pre-opening trend continuing?"""
    rows = []; S, g = setup(); W = weights(len(S), 1999)
    for n, c, l, y in (("Total sales", SALES, True, (2005, 2024)), ("Any drink", "brfss_drank30_pct", False, (2011, 2025)), ("Binge", "brfss_binge_pct", False, (2011, 2025)),
                       ("Heavy", "brfss_heavy_pct", False, (2011, 2025)), ("PLACEBO diabetes", "brfss_diabetes_pct", False, (2011, 2025)), ("PLACEBO obesity", "brfss_obese_pct", False, (2011, 2025))):
        a, ev, k = cs(mat(c, S, *y, l), g, np.arange(y[0], y[1] + 1), W)
        pre = np.array([-6, -5, -4, -3, -2]); x = pre + 1; slope = sum(xi * ev[e] for xi, e in zip(x, pre)) / (x ** 2).sum()   # line through 0 at e=-1
        post = [e for e in range(1, 8) if e in ev]; w = np.array([k[e] for e in post]); w = w / w.sum()
        raw = sum(wi * ev[e] for wi, e in zip(w, post)); adj = sum(wi * (ev[e] - slope * (e + 1)) for wi, e in zip(w, post))
        q = lambda v: (round(v[0], 2), *np.percentile(v[1:], [2.5, 97.5]).round(2))
        rows.append(dict(outcome=n, pre_slope_per_year=q(slope), effect_raw_e1_7=q(raw), effect_net_of_trend=q(adj)))
    d = pd.DataFrame(rows); d.to_csv(OUT / "did_pretrend_adjusted.csv", index=False); print(d.to_string(index=False))

def share():
    q = P[P.year.isin([2021, 2024])].copy(); ex = q.groupby("year").apply(lambda d: np.average(d.cannabis_retail_share_of_year, weights=d.pop21_niaaa)); dx = ex[2024] - ex[2021]
    N = pd.read_csv(R / "clean/national_year.csv").set_index("year")[SALES]; tot = np.log(N[2024] / N[2021]) * 100
    print("share of adults 21+ living with open stores", ex.round(3).to_dict(), "national change", round(tot, 2))
    m = pd.read_csv(OUT / "did_main.csv").iloc[0]; r = pd.read_csv(OUT / "did_robustness.csv")
    for n, v in (("estimate", m.att), ("CI low", m.ci_low), ("CI high", m.ci_high), ("lowest CI bound of any sales spec", r[~r.spec.str.contains("PLACEBO")].ci_low.min())):
        print(f"  {n}: effect {v:.2f} -> contributes {v*dx:+.2f} points of {tot:.2f} ({v*dx/tot:+.0%} of the decline)")
    q["grp"] = np.select([q.cannabis_first_retail_year <= 2020, q.cannabis_first_retail_year.between(2021, 2024)], ["stores by 2020", "opened 2021-24"], "no stores by 2024")
    t = q.groupby(["grp", "year"])[["ethanol_gal_total", "pop21_niaaa"]].sum(); t = (t.ethanol_gal_total / t.pop21_niaaa).unstack(); t["pct_change"] = (t[2024] / t[2021] - 1) * 100; print(t.round(3)); t.to_csv(OUT / "decline_by_store_status.csv")

def ri():
    rng = np.random.default_rng(7); S, g = setup()
    for n, c, l, y in (("sales", SALES, True, (2005, 2024)), ("any drink", "brfss_drank30_pct", False, (2011, 2025)), ("binge", "brfss_binge_pct", False, (2011, 2025)),
                       ("heavy", "brfss_heavy_pct", False, (2011, 2025)), ("PLACEBO diabetes", "brfss_diabetes_pct", False, (2011, 2025))):
        if len(sys.argv) > 2 and sys.argv[2] != n: continue      # e.g. "ri sales" to run outcomes in parallel
        Y = mat(c, S, *y, l); yrs = np.arange(y[0], y[1] + 1); one = np.ones((1, len(S))); a = cs(Y, g, yrs, one)[0][0]
        z = np.array([cs(Y, rng.permutation(g), yrs, one)[0][0] for _ in range(1000)])
        print(f"randomization inference {n}: att {a:.2f}, p = {(np.abs(z) >= abs(a)).mean():.3f}, placebo sd {z.std():.2f}")
    # known-truth test: inject a -5 effect into pure-control-like data
    Y = mat(SALES, S, 2005, 2024, True); yrs = np.arange(2005, 2025); one = np.ones((1, len(S))); base = cs(Y, g, yrs, one)[0][0]
    Z = Y + np.where(yrs[None, :] >= g[:, None], -5.0, 0); print("recovery of injected -5.00:", round(cs(Z, g, yrs, one)[0][0] - base, 3))
def chart():
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    E = pd.read_csv(OUT / "did_event_study.csv"); plt.rcParams.update({"font.family": "Segoe UI", "text.color": "#191919"})
    f, ax = plt.subplots(1, 2, figsize=(11, 4.9), dpi=150)
    for a, o, t, u in ((ax[0], "Total alcohol sales (primary)", "Alcohol sales: no visible change", "% difference in sales per adult 21+"),
                       (ax[1], "Any drink in 30 days", "Share who drink: already falling before stores", "Percentage-point difference")):
        d = E[E.outcome == o]; d = pd.concat([d, pd.DataFrame([dict(e=-1, att=0, lo=0, hi=0)])]).sort_values("e")
        a.axhline(0, color="#666666", lw=1); a.axvline(-.5, color="#666666", lw=1, ls=(0, (4, 3))); a.vlines(d.e, d.lo, d.hi, color="#9dc8f7", lw=3)
        a.plot(d.e, d.att, color="#257de0", lw=2, marker="o", ms=7, mec="white", mew=1.5)
        a.set_title(t, loc="left", fontsize=12.5, weight="semibold", pad=12); a.set_ylabel(u, color="#666666"); a.set_xlabel("Years since first store opened", color="#666666")
        a.set_xticks(range(-6, 8)); a.tick_params(colors="#666666", length=0); a.grid(axis="y", color="#ececec"); a.set_axisbelow(True); a.margins(y=.12)
        for k in a.spines.values(): k.set_visible(False)
        a.text(-.4, a.get_ylim()[1], "stores open", va="top", fontsize=9, color="#666666")
    f.text(.01, .01, "States with licensed marijuana stores vs. states without, relative to the year before opening. Bars are 95% intervals. Later years rest on fewer states.", fontsize=9, color="#666666")
    f.tight_layout(rect=(0, .04, 1, 1), w_pad=3); f.savefig(OUT / "did_event_study.png")
if __name__ == "__main__": globals()[sys.argv[1]]()
