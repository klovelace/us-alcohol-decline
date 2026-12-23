"""Screens and remote work: who changed, and does either go with fewer evenings out? ATUS has no drinking, so evenings out (friends, bar/restaurant 7pm-4am, party) stand in."""
import sys, zipfile
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.formula.api as smf
R = Path(__file__).resolve().parents[2] / "data/alcohol_decline"
def rd(s, f, cols): return pd.read_csv(zipfile.ZipFile(R/f"raw/atus/{s}/atus{s}-0325.zip").open(f), usecols=cols)
x = rd("sum", "atussum_0325.dat", ["TUCASEID", "TELFS", "TUDIARYDAY", "TUYEAR", "t120303", "t120307", "t120308"]); keep = set(x[x.TUYEAR >= 2011].TUCASEID)
a = rd("act", "atusact_0325.dat", ["TUCASEID", "TUACTDUR24", "TRTIER1P", "TEWHERE"]); a = a[(a.TRTIER1P == 5) & a.TUCASEID.isin(keep)]; a["home"] = a.TUACTDUR24.where(a.TEWHERE == 1, 0); w = a.groupby("TUCASEID").agg(work=("TUACTDUR24", "sum"), home=("home", "sum")).reset_index()
s = pd.read_parquet(R/"raw/atus/sum.parquet").merge(pd.read_parquet(R/"raw/atus/act.parquet"), on="TUCASEID").merge(x.drop(columns="TUYEAR"), on="TUCASEID", suffixes=("", "_x")).merge(w, how="left", on="TUCASEID").rename(columns={"TUFNWGTP": "w", "TUYEAR": "year", "TEAGE": "age"}); s = s[(s.year >= 2011) & (s.year != 2020) & (s.age >= 18)]
s[["work", "home"]] = s[["work", "home"]].fillna(0); s["dig"] = s.t120307 + s.t120308; s["tv"] = s.t120303; s["out"] = 100.*((s.parties > 0) | (s.bar_rest_night > 0) | (s.friends_night > 0)); s["wd"] = s.TUDIARYDAY.between(2, 6); s["job"] = (s.work >= 240) & s.wd; s["wfh"] = np.where(s.job, (s.home >= .9*s.work).astype(float), np.nan)
def mu(g, c): g = g[g[c].notna()]; m = (g.w*g[c]).sum()/g.w.sum(); return m, 1.96*np.sqrt((g.w**2*(g[c]-m)**2).sum())/g.w.sum()
P = {"2017-19": (2017, 2019), "2021-22": (2021, 2022), "2024-25": (2024, 2025)}
for lab, lo, hi in (("18-34", 18, 34), ("35-54", 35, 54), ("55+", 55, 99)):
    g = s[s.age.between(lo, hi)]; print(lab, {v: [f"{mu(g[g.year.between(*k)], v)[0]:.1f}" + (f"+/-{mu(g[g.year.between(*k)], v)[1]:.1f}") for k in P.values()] for v in ("dig", "tv", "out")}); print("    share of full weekday workdays worked at home %", [f"{100*mu(g[g.year.between(*k)], 'wfh')[0]:.0f}" for k in P.values()])
print("\nSame-day link, adjusted for age, sex, weekday, year; ages 18-64"); r = s[s.age <= 64].copy(); r["dh"] = r.dig/60; r["ab"] = pd.cut(r.age, [17, 24, 34, 44, 54, 64]).astype(str)
for q, d, v in (("each extra hour of games/computer -> evening out (points)", r, "dh"), ("same, 2021 on, ages 18-34", r[(r.year >= 2021) & (r.age <= 34)], "dh"), ("worked at home v away, workdays 2021 on -> evening out", r[r.job & (r.year >= 2021)], "wfh")):
    f = smf.wls(f"out~{v}+C(ab)+C(TESEX)+C(TUDIARYDAY)+C(year)", d, weights=d.w).fit(cov_type="HC1"); print(f"  {q}: {f.params[v]:+.2f} [{f.conf_int().loc[v,0]:+.2f}, {f.conf_int().loc[v,1]:+.2f}], mean {mu(d,'out')[0]:.1f}, n={len(d)}")
