"""Synthetic control: licensed marijuana stores -> alcohol sales. Design fixed before results were seen.
Treated     states whose stores opened 2014-2023 (at least one full year of data after). Ohio (2024) has no full year.
Donors      states with no stores through 2024 (MN and DE open in 2025). VA, DC excluded, as in the DiD.
Primary     log ethanol gallons per adult 21+ x100; weights >= 0, sum to 1, fitted on every year 2000..g-1 after removing each
            state's own pre-opening mean (Ferman-Pinto demeaned version, since NH, NV etc. sit outside the range of donors).
Estimate    mean over treated states of the average gap in years g+1..2024 (year g is partial and left out).
Inference   placebo: each donor gets each opening year; the average is compared with draws (WITH replacement, one donor per treated state).
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import nnls
R = Path(__file__).resolve().parents[2] / "data/alcohol_decline"; OUT = R / "results"; P = pd.read_csv(R / "clean/state_year_panel.csv"); G = P.groupby("state").cannabis_first_retail_year.first()
SALES = "ethanol_gal_pc21_total"
def mat(c, log, y0, y1): Y = P[P.year.between(y0, y1)].pivot(index="state", columns="year", values=c); return 100*np.log(Y) if log else Y
def sc(y, X, pre, mode="demean", lam=None):
    """y (T,), X (T,J) -> gap (T,), weights."""
    a, B = (y[pre].mean(), X[pre].mean(0)) if mode != "classic" else (0, 0); yy, XX = y-a, X-B; k = 1e3*max(1, np.abs(XX[pre]).max())
    w = nnls(np.r_[XX[pre], k*np.ones((1, X.shape[1]))], np.r_[yy[pre], k], maxiter=5000)[0]; w = w/w.sum()
    if mode == "ridge":                                                         # augmented: ridge correction of remaining pre-period misfit
        Z = XX[pre]; Z = Z-Z.mean(1, keepdims=True); l = np.linalg.eigvalsh(Z@Z.T).max()*.1; w = w + Z.T@np.linalg.solve(Z@Z.T+l*np.eye(len(Z)), yy[pre]-XX[pre]@w)
    return yy-XX@w, w
def study(c=SALES, log=True, y=(2000, 2024), mode="demean", gmin=2014, drop=(), donors=None, shift=0, inject=0, n=20000, minpre=5, full=False):
    Y = mat(c, log, *y); yrs = np.array(Y.columns); D = [s for s in Y.index if s not in ("VA", "DC") and not G[s] <= min(y[1], 2024) and s not in drop]; D = D if donors is None else [s for s in D if s in donors]
    if not log: D = [s for s in D if Y.loc[s].notna().all()]                    # survey: drop donors with gaps, not the years
    T = [s for s in Y.index if gmin <= G[s] <= y[1]-1 and s not in drop]; V = Y.to_numpy(float); ix = {s: i for i, s in enumerate(Y.index)}
    ok = ~np.isnan(V[[ix[d] for d in D]]).any(0); X = V[[ix[d] for d in D]].T
    def one(v, X, g, real_g):
        good = ok & ~np.isnan(v); pre = good & (yrs < g); po = good & (yrs > g) & ((yrs < real_g) if shift else True)
        if pre.sum() < minpre or not po.any(): return None
        gap, w = sc(np.where(good, v, 0), np.where(good[:, None], X, 0), pre, mode); gap[~good] = np.nan; return gap[po].mean(), np.sqrt((gap[pre]**2).mean()), np.sqrt((gap[po]**2).mean()), gap, w
    rows, plc, gaps, W, pg = [], {}, {}, {}, {}
    for s in T:
        g = int(G[s])-shift; v = V[ix[s]].copy(); v[yrs > g] += inject; r = one(v, X, g, int(G[s]))
        if r is None: continue
        if g not in plc:
            q = [one(X[:, j], np.delete(X, j, 1), g, int(G[s])) for j in range(len(D))]; plc[g] = np.array([[a[0], a[1], a[2]] for a in q]); pg[g] = np.array([a[3] for a in q])
        z = plc[g]; rows.append(dict(state=s, opened=g, effect=r[0], pre_rmse=r[1], placebo_pre_rmse=np.median(z[:, 1]), p=(1+(z[:, 2]/z[:, 1] >= r[2]/r[1]).sum())/(1+len(z)))); gaps[s] = r[3]; W[s] = dict(zip(D, r[4]))
    t = pd.DataFrame(rows); rng = np.random.default_rng(5); dr = np.mean([plc[g][rng.integers(len(D), size=n), 0] for g in t.opened], axis=0); dr = dr-dr.mean()
    e = t.effect.mean(); o = dict(att=e, lo=e-np.percentile(dr, 97.5), hi=e-np.percentile(dr, 2.5), p=(np.abs(dr) >= abs(e)).mean(), median=t.effect.median(), n=len(t), donors=len(D), pre_rmse=t.pre_rmse.mean())
    return (o, t, gaps, W, pg, yrs, D) if full else o
def show(L): print(pd.DataFrame(L).set_index("spec").round(2).to_string())
def main():
    o, t, gaps, W, *_ = study(full=True); print({k: round(float(v), 2) for k, v in o.items()}); print(t.sort_values("effect").round(2).to_string(index=False)); t.to_csv(OUT/"synth_states.csv", index=False)
    w = pd.DataFrame(W).T; print("\nmain donors:", w.mean().sort_values(ascending=False).head(8).round(2).to_dict()); print("largest single weight per state:", w.max(axis=1).round(2).to_dict()); w.to_csv(OUT/"synth_weights.csv")
def robust():
    L = []; ad = lambda s, **k: L.append(dict(spec=s, **study(**k)))
    ad("Primary"); ad("Classic (levels, no demeaning)", mode="classic"); ad("Ridge-augmented", mode="ridge"); ad("Fit on 2005 on", y=(2005, 2024)); ad("Fit on 2010 on", y=(2010, 2024), minpre=4)
    ad("Stop in 2019", y=(2000, 2019)); ad("Stores opened 2018+", gmin=2018); ad("Drop cross-border states (NH DE NV ID WY)", drop=("NH", "DE", "NV", "ID", "WY"))
    j = tuple(P[(P.flag_sales_jump_over_8pct == 1) & P.year.between(2005, 2024)].state.unique()); ad(f"Drop states with sales jumps >8% ({len(j)})", drop=j)
    for b in ("beer", "wine", "spirits"): ad(b.title(), c=f"ethanol_gal_pc21_{b}")
    ad("Time-varying ABV", c=SALES+"_varabv"); ad("PLACEBO: 4 years early", shift=4); show(L); pd.DataFrame(L).to_csv(OUT/"synth_robustness.csv", index=False)
    b = L[0]["att"]; print("injected -5 recovered as", round(study(inject=-5)["att"]-b, 2))
    a = {s: study(drop=(s,), n=10)["att"] for s in G.index if s not in ("VA", "DC")}; a = pd.Series(a).sort_values(); print("leave-one-out (treated or donor):", a.iloc[[0, 1, -2, -1]].round(2).to_dict())
def survey():
    L = [dict(spec=n, **study(c=c, log=False, y=(2011, 2025), gmin=2017, minpre=6)) for n, c in (("Any drink", "brfss_drank30_pct"), ("Binge", "brfss_binge_pct"), ("Heavy", "brfss_heavy_pct"), ("Any drink 18-24", "brfss_drank30_pct_18_24"), ("Any drink 25-34", "brfss_drank30_pct_25_34"), ("PLACEBO diabetes", "brfss_diabetes_pct"), ("PLACEBO obesity", "brfss_obese_pct"))]; show(L)
    for n, c in (("Any drink", "brfss_drank30_pct"), ("Heavy", "brfss_heavy_pct"), ("PLACEBO diabetes", "brfss_diabetes_pct")):
        kw = dict(c=c, log=False, y=(2011, 2025), gmin=2017, minpre=6); print(n, "| 3 yrs early:", {k: round(float(v), 2) for k, v in study(**{**kw, "gmin": 2020, "minpre": 5}, shift=3).items()}, "| ridge:", {k: round(float(v), 2) for k, v in study(**kw, mode="ridge").items()})
    o, t, *_ = study(c="brfss_heavy_pct", log=False, y=(2011, 2025), gmin=2017, minpre=6, full=True); print(t.round(2).to_string(index=False)); print("donors", _[-1])
def share():
    for mode, dr0 in (("demean", ()), ("ridge", ()), ("demean", ("CA",)), ("ridge", ("CA",))):
        o, t, gaps, W, pg, yrs, D = study(full=True, mode=mode, drop=dr0); pop = P[P.year == 2024].set_index("state").pop21_niaaa; i1, i0 = [int(np.where(yrs == k)[0][0]) for k in (2024, 2021)]; tot = pop.sum()
        N = pd.read_csv(R/"clean/national_year.csv").set_index("year")[SALES]; nat = 100*np.log(N[2024]/N[2021]); f = lambda gap, g: gap[i1]-(gap[i0] if g <= 2021 else 0)
        c = sum(pop[s]/tot*f(gaps[s], G[s]) for s in gaps); rng = np.random.default_rng(3); dr = np.zeros(20000)
        for s in gaps: z = np.array([f(q, G[s]) for q in pg[int(G[s])]]); dr += pop[s]/tot*z[rng.integers(len(z), size=20000)]
        dr -= dr.mean(); lo, hi = c-np.percentile(dr, [97.5, 2.5]); print(f"{mode} without {dr0}: stores' contribution 2021-24 {c:+.2f} [{lo:+.2f}, {hi:+.2f}] of {nat:.2f} log points -> share {c/nat:+.0%} [{hi/nat:+.0%}, {lo/nat:+.0%}]")
if __name__ == "__main__": globals()[sys.argv[1]]()
