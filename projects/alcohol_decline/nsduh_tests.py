"""NSDUH 2021-25: drinking by age; marijuana users v non-users. SEs linearised over strata and PSUs, allowing for the same areas being sampled each year."""
import sys, numpy as np, pandas as pd, statsmodels.formula.api as smf
from pathlib import Path
DIR = Path(__file__).resolve().parents[2]/"data/alcohol_decline/clean"; a, b = pd.read_parquet(DIR/"nsduh_2124.parquet"), pd.read_parquet(DIR/"nsduh_25.parquet"); a["w"] = a.ANALWT2_C1; b["w"] = b.ANALWT2_C; D = pd.concat([a, b], ignore_index=True)
for c in ("ALCMON", "ALCYR", "BNGDRKMON", "MRJMON", "CBDHMPMON", "ALCFLAG"): D[c] = pd.to_numeric(D[c], errors="coerce").where(lambda s: s.isin([0, 1])).astype(float)
D["days"] = np.where(D.IRALCFM <= 30, D.IRALCFM, 0.); D["drinks"] = np.where(D.ALCMON == 0, 0., np.where(D.ALCUS30D <= 60, D.days*D.ALCUS30D.clip(upper=20)/4.29, np.nan)); D["one"] = 1.
def lin(terms, d=D):
    """terms: list of (coef, mask, column); returns estimate, se of the linear combination of weighted means"""
    e = 0; u = pd.Series(0., index=d.index)
    for k, q, c in terms:
        q = q & d[c].notna(); W = d.w[q].sum(); m_ = (d.w[q]*d.loc[q, c]).sum()/W; e += k*m_; u[q] += k*d.w[q]*(d.loc[q, c]-m_)/W
    t = u.groupby([d.VESTR_C, d.VEREP]).sum(); g = t.groupby(level=0); n = g.transform("size"); return e, np.sqrt((((t-g.transform("mean"))**2)*n/(n-1).clip(lower=1)).sum())
Y = lambda y: D.YEAR == y; ch = lambda q, c, y0, y1=2025, s=100: (lambda r: f"{s*r[0]:+.1f} +/-{196*r[1]*s/100:.1f}")(lin([(1, q & Y(y1), c), (-1, q & Y(y0), c)])); lv = lambda q, c, y, s=100: round(s*lin([(1, q & Y(y), c)])[0], 1)
al = D.AGE3 >= 1; ad = D.AGE3 >= 4; G = {"18-25": D.AGE3.between(4, 6), "26-34": D.AGE3.between(7, 8), "35-49": D.AGE3 == 9, "50-64": D.AGE3 == 10, "65+": D.AGE3 == 11, "18-49": D.AGE3.between(4, 9), "50+": D.AGE3 >= 10, "18+": ad}
if sys.argv[1] == "age":
    print("check v published (47.4 48.7 47.5 46.6 44.4; binge 21.7 21.7 21.7 20.1 19.5; marijuana 13.2 15.0 15.4 15.4 15.1)"); [print("  ", c, [lv(al, c, y) for y in range(2021, 2026)]) for c in ("ALCMON", "BNGDRKMON", "MRJMON")]
    for c, s, n in (("ALCMON", 100, "drank past month %"), ("ALCYR", 100, "drank past year %"), ("BNGDRKMON", 100, "binge %"), ("drinks", 1, "drinks per week, everyone")):
        print("\n"+n); [print(f"  {g:6}", [lv(q, c, y, s) if s == 100 else round(lin([(1, q & Y(y), c)])[0], 2) for y in range(2021, 2026)], "| 21-25", ch(q, c, 2021, s=s), "| 22-25", ch(q, c, 2022, s=s), "| 24-25", ch(q, c, 2024, s=s)) for g, q in G.items()]
    r = lambda y0: lin([(1, G["18-49"] & Y(2025), "ALCMON"), (-1, G["18-49"] & Y(y0), "ALCMON"), (-1, G["50+"] & Y(2025), "ALCMON"), (1, G["50+"] & Y(y0), "ALCMON")]); print("\nextra fall 18-49 v 50+:", {y0: f"{100*r(y0)[0]:+.1f} +/-{196*r(y0)[1]:.1f}" for y0 in (2021, 2022, 2024)})
else:
    U, N = D.MRJMON == 1, D.MRJMON == 0
    D["mo"] = (U & (D.ALCMON == 0))*1.; D["both"] = (U & (D.ALCMON == 1))*1.; D["ao"] = (N & (D.ALCMON == 1))*1.; D["no"] = (N & (D.ALCMON == 0))*1.
    D["anycan"] = ((D.MRJMON == 1) | (D.CBDHMPMON == 1))*1.; D["hemponly_nodrink"] = ((D.CBDHMPMON == 1) & U.eq(False) & (D.ALCMON == 0))*1.
    for g in ("18+", "18-25", "26-34", "35-49", "50+", "18-49"):
        q = G[g]; print(f"\n{g}: marijuana {[lv(q, 'MRJMON', y) for y in range(2021, 2026)]}; hemp/CBD {[lv(q, 'CBDHMPMON', y) if y > 2021 else None for y in range(2021, 2026)]}")
        for y0 in (2021, 2022, 2024): x = lin([(1, q & U & Y(2025), "ALCMON"), (-1, q & U & Y(y0), "ALCMON"), (-1, q & N & Y(2025), "ALCMON"), (1, q & N & Y(y0), "ALCMON")]); print(f"  {y0}-25 drink: users {lv(q & U, 'ALCMON', y0)}->{lv(q & U, 'ALCMON', 2025)} ({ch(q & U, 'ALCMON', y0)}); non-users {lv(q & N, 'ALCMON', y0)}->{lv(q & N, 'ALCMON', 2025)} ({ch(q & N, 'ALCMON', y0)}); extra fall in users {100*x[0]:+.1f} +/-{196*x[1]:.1f} | marijuana only {ch(q, 'mo', y0)}, both {ch(q, 'both', y0)}, alcohol only {ch(q, 'ao', y0)}, neither {ch(q, 'no', y0)}")
    h = D.CBDHMPMON == 1; q = ad; print("\nhemp/CBD users past month, 2022-25 drink:", ch(q & h, "ALCMON", 2022), "| no hemp or marijuana:", ch(q & N & (D.CBDHMPMON == 0), "ALCMON", 2022), "| hemp-only non-drinkers share", ch(q, "hemponly_nodrink", 2022))
    d = D[ad & D.ALCMON.notna() & D.MRJMON.notna() & D.YEAR.isin([2022, 2025])].copy(); d["post"] = (d.YEAR == 2025)*1.; d["y"] = 100*d.ALCMON; d["cl"] = d.VESTR_C*10+d.VEREP
    f = smf.wls("y ~ MRJMON*post + C(AGE3)*post + C(IRSEX)*post + C(NEWRACE2) + C(EDUHIGHCAT) + C(INCOME)", d, weights=d.w).fit(cov_type="cluster", cov_kwds={"groups": d.cl}); print("adjusted 2022-25: extra change in users", f.params["MRJMON:post"].round(1), f.conf_int().loc["MRJMON:post"].round(1).tolist(), "| users v non-users", f.params["MRJMON"].round(1))
