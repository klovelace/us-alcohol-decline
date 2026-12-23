"""Drinking by age x income/education, and participation vs amount split. 2021 -> 2025, same states."""
from check_2025_drop import D, m, R
import numpy as np, pandas as pd
d = D[D.year.isin([2021, 2022, 2023, 2024, 2025])].copy(); d["age"] = np.select([d.ageg <= 1, d.ageg <= 3, d.ageg <= 5], ["18-24", "25-44", "45-64"], "65+")
d["inc"] = d.incg.map({1: "<$35k", 2: "<$35k", 3: "$35-100k", 4: "$35-100k", 5: "$35-100k", 6: "$100k+", 7: "$100k+"}); d["edu"] = d.educ.map({1: "no degree", 2: "no degree", 3: "some college", 4: "college grad"})
print("income codes:", d.incg.value_counts().sort_index().to_dict()); rows = []
for by in ("inc", "edu"):
    for k, g in d.dropna(subset=[by]).groupby(["age", by]):
        A, B = g[g.year == 2021], g[g.year == 2025]; (p, e), (q, f), (u, i), (v, j) = m(A, "any"), m(B, "any"), m(A, "dpw_cap"), m(B, "dpw_cap")
        rows.append((by, *k, len(B), 100*p, 100*q, 100*(q-p), 196*np.hypot(e, f), u, v, 100*(v/u-1)))
t = pd.DataFrame(rows, columns="by age level n2025 any21 any25 chg moe dpw21 dpw25 dpw_pct".split()); t.to_csv(R / "results/person_age_income.csv", index=False); print(t.round(2).to_string())
print("\nAll adults: fall in drinks/week split into fewer drinkers vs less per drinker")
for lab, g in [("all", d)] + list(d.groupby("age")):
    (p, q), (u, v) = [m(g[g.year == y], "any")[0] for y in (2021, 2025)], [m(g[g.year == y], "dpw_drinkers")[0] for y in (2021, 2025)]
    T = np.log(q*v/(p*u)); print(f"{lab}: drinks/week {p*u:.2f}->{q*v:.2f} ({100*(q*v/(p*u)-1):+.1f}%), fewer drinkers {100*np.log(q/p)/T:.0f}%, less per drinker {100*np.log(v/u)/T:.0f}%")
