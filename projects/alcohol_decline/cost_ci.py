"""State bootstrap (1,000 draws) for the income-rank gradient and the share of the fall beyond unsqueezed owners."""
import numpy as np, pandas as pd
from scipy.interpolate import PchipInterpolator as I
from cost_people import D, sh
rng = np.random.default_rng(1); st = np.sort(D.state_fips.unique()); d = D[D.year.isin([2021, 2025])].copy()
def cube(g, keys, c):
    g = g[g[c].notna()]; a = pd.DataFrame({"w": g.wt, "x": g.wt * g[c], **{k: g[k] for k in ["state_fips", "year"] + keys}}).groupby(["state_fips", "year"] + keys)[["w", "x"]].sum()
    lv = [st, [2021, 2025]] + [sorted(g[k].dropna().unique()) for k in keys]; a = a.reindex(pd.MultiIndex.from_product(lv), fill_value=0); return a.to_numpy().reshape(*[len(l) for l in lv], 2)
def rank(C, W):
    t = np.tensordot(W, C, (0, 0)); o = []
    for y in (0, 1): w, x = t[y, :, 0], t[y, :, 1]; f = I(np.r_[0, np.cumsum(w)/w.sum()], np.r_[0, np.cumsum(x)/w.sum()]); o.append([f(.5)*2, (f(1)-f(.5))*2])
    return np.array(o)
def share(C, W):
    t = np.tensordot(W, C, (0, 0)); s = sh.to_numpy(); r = lambda q: (s * q[..., 1] / q[..., 0]).sum(-1); un = r(t[:, :, 1]); al = r(t.sum(2)); return al[1]-al[0], un[1]-un[0], (un[1]/un[0]-1)*al[0]
W = np.r_[np.ones((1, len(st))), rng.multinomial(len(st), np.ones(len(st))/len(st), 1000)]; ci = lambda v: f"{v[0]:+.2f} [{np.percentile(v[1:],2.5):+.2f}, {np.percentile(v[1:],97.5):+.2f}]"
for c, k in (("any", 100), ("dpw_cap", 1)):
    g = d[d.incg.between(1, 7) & d.ageg.between(2, 5)]; C = cube(g, ["incg"], c); z = np.array([rank(C, w) for w in W]); pt = (z[:, 1]-z[:, 0])*k; pc = 100*(z[:, 1]/z[:, 0]-1)
    print(c, "ages 25-64 poorer half change", ci(pt[:, 0]), "richer half", ci(pt[:, 1]), "gap", ci(pt[:, 0]-pt[:, 1]), "| % change gap", ci(pc[:, 0]-pc[:, 1]))
    C = cube(d[d.owner_nobarrier.notna()], ["ageg", "owner_nobarrier"], c); z = np.array([share(C, w) for w in W]); print("   share of fall beyond unsqueezed owners, %: same points", ci(100*(1-z[:, 1]/z[:, 0])), "same percent", ci(100*(1-z[:, 2]/z[:, 0])))
