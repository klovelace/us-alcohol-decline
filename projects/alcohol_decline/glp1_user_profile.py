"""How much did likely GLP-1 users drink, and how much of it was heavy drinking? NSDUH adults, 2021-23, weighted to match who uses GLP-1s (CDC MMWR 75(44) by sex, weight, diabetes; RAND 2025 by age)."""
import numpy as np, pandas as pd
from pathlib import Path
R = Path(__file__).resolve().parents[2]/"data/alcohol_decline"; a = pd.read_parquet(R/"clean/nsduh_2124.parquet"); x = pd.read_parquet(R/"clean/nsduh_bmi_2124.parquet"); assert (a.QUESTID2.values == x.QUESTID2.values).all() and (a.YEAR.values == x.YEAR.values).all()
a["bmi"] = pd.to_numeric(x.bmi).values; a["diab"] = x.diab.values; d = a[(a.AGE3 >= 4) & a.YEAR.isin([2021, 2022, 2023])].copy(); d["w"] = d.ANALWT2_C1
d["dm"] = np.where(d.diab == 1, 1, np.where(d.diab.isin([2, 99]), 0, np.nan))   # 99 = skipped because no listed condition
d["days"] = np.where(d.IRALCFM <= 30, d.IRALCFM, 0.); d["dpw"] = np.where(d.ALCMON == 0, 0., np.where(d.ALCUS30D <= 60, d.days*d.ALCUS30D.clip(upper=20)/4.29, np.nan))
d = d.dropna(subset=["bmi", "dm", "dpw"]).copy(); fem = d.IRSEX == 2; d["sex"] = fem.astype(int); d["heavy"] = d.dpw > np.where(fem, 7, 14); d["vheavy"] = d.dpw > np.where(fem, 21, 28)
d["age"] = pd.cut(d.AGE3, [3, 7, 9, 10, 11], labels=False); d["b"] = pd.cut(d.bmi, [0, 25, 30, 40, 99], right=False, labels=False)
T = {"sex": {0: 7.6, 1: 11.9}, "b": {0: 4.7, 1: 8.1, 2: 15.6, 3: 24.1}, "dm": {0: 5.7, 1: 47.4}, "age": {0: 3.3, 1: 11.2, 2: 18.5, 3: 13.1}}
T["age"] = {k: v*9.8/11.8 for k, v in T["age"].items()}; print("diabetic %", round(100*np.average(d.dm, weights=d.w), 1), "| n", len(d))
def rake(T):
    p = pd.Series(.098, index=d.index)
    for _ in range(200):
        for c, t in T.items():
            for k, v in t.items(): q = d[c] == k; p[q] = (p[q]*v/100/np.average(p[q], weights=d.w[q])).clip(upper=.95)
    return p
def prof(name, p):
    W = d.w*p; tot = np.average(d.dpw, weights=d.w); m = np.average(d.dpw, weights=W); h, v = d.heavy, d.vheavy; s = lambda q, W: 100*(W*d.dpw)[q].sum()/(W*d.dpw).sum()
    r = dict(group=name, users_pct=100*np.average(p, weights=d.w), drink_pct=100*np.average(d.ALCMON == 1, weights=W), drinks_week=m, rel_to_avg=m/tot, heavy_people_pct=100*np.average(h, weights=W), heavy_share_of_alcohol=s(h, W), vheavy_share_of_alcohol=s(v, W)); return r
one = pd.Series(1., index=d.index); u = rake(T); ob = (d.bmi >= 30)*1.; rows = [prof("All adults", one), prof("Likely users (CDC + RAND profile)", u), prof("Diabetics only", d.dm), prof("Obese, no diabetes", ob*(1-d.dm)), prof("Users without diabetes", u*(1-d.dm)), prof("Users with diabetes", u*d.dm)]
r = pd.DataFrame(rows); r.to_csv(R/"results/glp1_user_profile.csv", index=False); print(r.round(2).to_string(index=False)); print({c: {k: round(100*np.average(u[d[c] == k], weights=d.w[d[c] == k]), 1) for k in t} for c, t in T.items()})
rng = np.random.default_rng(1); s = d.groupby([d.VESTR_C, d.VEREP]).ngroup().values; k = s.max()+1; z = []
W, Wu, y, h = d.w.values, (d.w*u).values, d.dpw.values, d.heavy.values; ag = lambda v: np.bincount(s, v, k); A = [ag(v) for v in (W, W*y, Wu, Wu*y, Wu*y*h)]
for _ in range(2000): n = np.bincount(rng.integers(0, k, k), minlength=k); q = [(n*v).sum() for v in A]; z.append((q[3]/q[2]/(q[1]/q[0]), q[4]/q[3]))
print("95% range, rel and heavy share:", np.percentile(z, [2.5, 97.5], axis=0).round(3).T.tolist())
