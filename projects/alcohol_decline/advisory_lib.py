"""Shared functions for the advisory test (see advisory_plan.md)."""
import numpy as np, pandas as pd
from pathlib import Path
from scipy import stats
R = Path(__file__).resolve().parents[2]/"data/alcohol_decline"
FIPS = dict(AL=1,AK=2,AZ=4,AR=5,CA=6,CO=8,CT=9,DE=10,DC=11,FL=12,GA=13,HI=15,ID=16,IL=17,IN=18,IA=19,KS=20,KY=21,LA=22,ME=23,MD=24,MA=25,MI=26,MN=27,MS=28,MO=29,MT=30,NE=31,NV=32,NH=33,NJ=34,NM=35,NY=36,NC=37,ND=38,OH=39,OK=40,OR=41,PA=42,RI=44,SC=45,SD=46,TN=47,TX=48,UT=49,VT=50,VA=51,WA=53,WV=54,WI=55,WY=56)
ctl = pd.read_csv(R/"results/advisory_state_controls.csv", index_col=0); ctl.index = ctl.index.astype(int)
cells = pd.read_parquet(R/"results/advisory_cells.parquet"); cells.loc[cells.outcome == "smoker", "y"] = cells.y[cells.outcome == "smoker"]
def dev(outcome, months, pw):
    """State x year mean over the given months, after removing each month's national mean."""
    c = cells[(cells.outcome == outcome) & cells.month.isin(months) & cells.year.between(2022, 2025)].copy()
    c["g"] = c.w if pw else c.n                                  # month weights within a state
    s = c.groupby(["state", "year"]).g.transform("sum"); P = ctl["pop"].reindex(c.state).values if pw else 1.
    c["h"] = c.g/s*P; m = c.assign(hy=c.h*c.y).groupby(["year", "month"])[["hy", "h"]].sum(); m = (m.hy/m.h).rename("nat")
    c = c.join(m, on=["year", "month"]); c["r"] = c.g*(c.y-c.nat); g = c.groupby(["state", "year"])[["r", "g"]].sum(); return (g.r/g.g).unstack()
def change(outcome, post, pre, pw, months=range(2, 13)): d = dev(outcome, list(months), pw); return (d[post]-d[pre].mean(axis=1)).dropna()
def fit(y, x, pw, Z=None):
    """Weighted cross-state regression with HC3 margins. Returns coefficient, SE, half-width of 95% interval."""
    i = y.index.intersection(x.dropna().index); w = ctl["pop"].reindex(i).values if pw else np.ones(len(i)); w = w/w.mean()
    X = np.column_stack([np.ones(len(i)), x.reindex(i)]+([Z.reindex(i).values] if Z is not None else [])); Y = y.reindex(i).values
    B = np.linalg.inv((X*w[:, None]).T@X); b = B@(X*w[:, None]).T@Y; u = Y-X@b; h = w*np.einsum("ij,jk,ik->i", X, B, X); q = X*(w*u/(1-h))[:, None]; V = B@(q.T@q)@B
    se = V[1, 1]**.5; return b[1], se, stats.t.ppf(.975, len(i)-X.shape[1])*se, len(i)
