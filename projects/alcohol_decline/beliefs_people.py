"""HINTS (NCI) 2019, 2020, 2022, 2024: do people who believe alcohol is harmful drink less? Adjusted for age, sex, education, income, race. Survey weights, 50-replicate jackknife."""
import glob, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[2] / "data/alcohol_decline"; G = lambda k: [f for f in glob.glob(str(R / "raw/beliefs/HINTS*/**/*_public.dta"), recursive=True) if k in f.lower()][0]
def fit(d, y, X, W):
    ok = d[y].notna() & X.notna().all(axis=1); A = X[ok].to_numpy(float); v = d.loc[ok, y].to_numpy(float); B = []
    for j in range(W.shape[1]): w = W[ok.to_numpy(), j]; AW = A * w[:, None]; B.append(np.linalg.lstsq(AW.T @ A, AW.T @ v, rcond=None)[0])
    B = np.array(B); return B[0], np.sqrt(49/50 * ((B[1:] - B[0])**2).sum(0)), int(ok.sum()), (v * W[ok.to_numpy(), 0]).sum() / W[ok.to_numpy(), 0].sum()
rows, T = [], {}
SPEC = [("2019", "cycle3", "alcoholconditions_cancer", {1: "harm", 2: "none", 3: "dk"}, "Alcohol can cause cancer"), ("2020", "cycle4", "beer_cancerrisk", {1: "none", 2: "none", 3: "none", 4: "harm", 5: "harm", 6: "dk"}, "Beer raises cancer risk"), ("2022", "hints6", "increasecancer_alcohol", {1: "harm", 2: "harm", 3: "none", 4: "dk"}, "Alcohol raises cancer chance"), ("2022", "hints6", "alcoholriskhealth", {1: "none", 2: "none", 3: "harm", 4: "dk"}, "1-2 drinks/day raise health risk"), ("2024", "hints7", "alcohol_cancerrisk", {1: "none", 2: "none", 3: "harm", 4: "dk"}, "Alcohol raises cancer risk")]
for yr, key, q, M, lab in SPEC:
    d = pd.read_stata(G(key), convert_categoricals=False); d.columns = d.columns.str.lower(); pre = "tg_all_finwt" if "tg_all_finwt0" in d else "person_finwt"; W = d[[f"{pre}{i}" for i in range(51)]].to_numpy(float)
    dd = next(c for c in ("drinkdayspermonth", "drinkdaysperweek") if c in d); d["any"] = np.where(d[dd] >= 0, d[dd] > 0, np.nan); d["dpw"] = np.where(d.avgdrinksperweek >= 0, d.avgdrinksperweek.clip(upper=70), np.nan); d["dpw_dr"] = np.where(d["any"] == 1, d.dpw, np.nan)
    b = d[q].map(M); sex = next(c for c in ("birthgender", "birthsex", "genderc") if c in d); C = pd.concat([pd.get_dummies(d[c].where(d[c] > 0, 0).astype(int), prefix=c, drop_first=True) for c in ("agegrpb", sex, "educa", "hhinc", "raceethn5")], axis=1).astype(float); C = C.loc[:, C.sum() > 15]
    X = pd.concat([pd.Series(1.0, d.index, name="c"), (b == "harm").astype(float).where(b.notna()).rename("harm"), (b == "dk").astype(float).where(b.notna()).rename("dk")], axis=1)
    s = W[b.notna().to_numpy(), 0]; sh = {k: round(100*s[(b.dropna() == k).to_numpy()].sum()/s.sum(), 1) for k in ("harm", "none", "dk")}; print(f"\n{yr} {lab}: {sh}")
    X1 = X[["c", "harm"]]
    for y, k in (("any", 100), ("dpw", 1), ("dpw_dr", 1)):
        (r0, e0, n, mu), (r1, e1, _, _), (r2, e2, _, _) = fit(d, y, X1, W), fit(d, y, pd.concat([X1, C], axis=1), W), fit(d, y, pd.concat([X, C], axis=1), W)
        base = 1 if k == 100 else mu/100; f = lambda r, e, i: f"{r[i]*(100 if k==100 else 1/base):+.1f} (+/-{1.96*e[i]*(100 if k==100 else 1/base):.1f})"
        print(f"  {y:7s} mean {mu*k:.2f} n={n} | harm vs everyone else, {'points' if k==100 else '% of mean'}: raw {f(r0,e0,1)}, adjusted {f(r1,e1,1)} | adjusted, vs 'no harm': harm {f(r2,e2,1)}, don't know {f(r2,e2,2)}"); rows.append((yr, lab, y, n, mu, r1[1], e1[1], sh["harm"]))
    if yr == "2022" and "1-2" in lab:
        d["less"] = np.where(d.alcoholintent.isin([1, 2, 3]), d.alcoholintent == 1, np.nan); r = fit(d, "less", pd.concat([X1, C], axis=1), W); print(f"  drinkers intending to drink less: mean {100*r[3]:.1f}%, believers {100*r[0][1]:+.1f} points (+/-{196*r[1][1]:.1f}), n={r[2]}")
        for k, l in ((1, "18-34"), (2, "35-49"), (3, "50-64"), (4, "65-74"), (5, "75+")): z = (d.agegrpb == k) & b.notna(); print("   believes harm", l, round(100*(W[z, 0]*(b[z] == "harm")).sum()/W[z, 0].sum(), 1), end=";")
t = pd.DataFrame(rows, columns="year question outcome n mean gap se believers".split()); t.to_csv(R / "results/beliefs_people.csv", index=False)
print("\n\nShare of the 2021-25 fall if the whole gap were causal. Belief rise from Gallup (28% 2018, 39% 2023, 53% 2025); 2021 interpolated at 34.6 -> +18.4 points")
D0 = {"any": -3.25, "dpw": -14.9}
for _, r in t[(t.outcome != "dpw_dr") & (t.year >= "2022")].iterrows():
    k = 100 if r.outcome == "any" else 100/r["mean"]; f = lambda g: .184 * g * k / D0[r.outcome] * 100; print(f"  {r.year} {r.question} | {r.outcome}: {f(r.gap):.0f}% [{f(r.gap+1.96*r.se):.0f}, {f(r.gap-1.96*r.se):.0f}]")
a, c = .346*4.5 + .654*6.4, .53*4.5 + .47*6.4; print(f"  Gallup past-week drinkers (4.5 vs 6.4 drinks), unadjusted: {100*(c/a-1):.1f}% fall -> {100*(c/a-1)/-14.9*100:.0f}% of drinks-per-week drop; and 0% of the drop in who drinks (55% v 54%)")
