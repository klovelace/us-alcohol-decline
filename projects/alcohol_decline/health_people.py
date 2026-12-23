"""Did healthy-living people drive the fall? Person files, same states, 2021 vs 2025; age-standardised so ageing/mix does not matter."""
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from check_2025_drop import D, m, R
import numpy as np, pandas as pd
d = D[D.year.isin([2021, 2025])].dropna(subset=["exer", "smk", "obese"]).copy(); d["score"] = d.exer + (1 - d.smk) + (1 - d.obese); d["score"] = d.score.clip(lower=1)
sh = d.groupby(["ageg"]).wt.sum() / d.wt.sum(); rows = []
def std(g, c): return sum(sh[a] * m(h, c)[0] for a, h in g.groupby("ageg")), np.sqrt(sum((sh[a] * m(h, c)[1])**2 for a, h in g.groupby("ageg")))
for lab, k in [("score", x) for x in (1, 2, 3)] + [("exer", 0), ("exer", 1), ("smk", 0), ("smk", 1), ("obese", 0), ("obese", 1)]:
    g = d[d[lab] == k]; A, B = g[g.year == 2021], g[g.year == 2025]; (a, e), (b, f) = std(A, "any"), std(B, "any"); (u, _), (v, _) = std(A, "dpw_cap"), std(B, "dpw_cap")
    rows.append((lab, k, 100*A.wt.sum()/d[d.year == 2021].wt.sum(), 100*B.wt.sum()/d[d.year == 2025].wt.sum(), 100*a, 100*b, 100*(b-a), 196*np.hypot(e, f), u, v, 100*(v/u-1)))
t = pd.DataFrame(rows, columns="trait value share21 share25 any21 any25 change moe dpw21 dpw25 dpw_pct".split()); t.to_csv(R / "results/health_people.csv", index=False); print(t.round(2).to_string())
A, B = d[d.year == 2021], d[d.year == 2025]; w = lambda g: g.groupby(["ageg", "score"]).wt.sum() / g.wt.sum(); r = lambda g: pd.Series({k: m(h, "any")[0] for k, h in g.groupby(["ageg", "score"])}); sA, sB, rA, rB = w(A), w(B), r(A), r(B)
print("total change", round(100*((sB*rB).sum()-(sA*rA).sum()), 2), "| from more/fewer healthy people and age mix", round(100*((sB-sA)*(rA+rB)/2).sum(), 2), "| behaviour within groups", round(100*((rB-rA)*(sA+sB)/2).sum(), 2))
