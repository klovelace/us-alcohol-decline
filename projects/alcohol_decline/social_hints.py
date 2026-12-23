"""HINTS: social isolation (PROMIS T score, higher = more isolated) and drinking, adjusted; change 2022 -> 2024."""
import warnings; warnings.filterwarnings("ignore")
import contextlib, io
import numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()): from beliefs_people import G, fit
for yr, k in (("2022", "hints6"), ("2024", "hints7")):
    d = pd.read_stata(G(k), convert_categoricals=False); d.columns = d.columns.str.lower(); W = d[[f"person_finwt{i}" for i in range(51)]].to_numpy(float); t = d.promis_isolation_t.where(d.promis_isolation_t > 0); dd = "drinkdayspermonth" if "drinkdayspermonth" in d else "drinkdaysperweek"
    d["any"] = np.where(d[dd] >= 0, d[dd] > 0, np.nan); d["dpw"] = np.where(d.avgdrinksperweek >= 0, d.avgdrinksperweek.clip(upper=70), np.nan); d["t"] = t; sx = "birthgender" if "birthgender" in d else "birthsex"
    X = pd.concat([pd.Series(1.0, d.index, name="c"), ((t-50)/10).rename("iso")] + [pd.get_dummies(d[c].where(d[c] > 0, 0).astype(int), prefix=c, drop_first=True).astype(float) for c in ("agegrpb", sx, "educa", "hhinc", "raceethn5")], axis=1); X = X.loc[:, (X != 0).sum() > 15]
    mt = fit(d, "t", X[["c"]], W); a, b = fit(d, "any", X, W), fit(d, "dpw", X, W); print(f"{yr}: mean isolation {mt[0][0]:.1f} (+/-{1.96*mt[1][0]:.1f}); 10 points more isolated: any drink {100*a[0][1]:+.1f} points (+/-{196*a[1][1]:.1f}), drinks/wk {b[0][1]:+.2f} (+/-{1.96*b[1][1]:.2f}) on mean {b[3]:.2f}")
