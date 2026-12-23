"""Did financially squeezed people cut back more? Person files, 2021 vs 2025, same 44 states, age-standardised."""
import numpy as np, pandas as pd
from check_2025_drop import D, m, R, keep
H = []
for y in range(2019, 2026): H.append(pd.read_parquet(R / f"clean/brfss_hardship_{y}.parquet").assign(year=y))
raw = pd.concat([pd.read_parquet(R / f"clean/brfss_person_{y}.parquet", columns=["state_fips"]) for y in range(2019, 2026)], ignore_index=True); H = pd.concat(H, ignore_index=True); assert len(raw) == len(H)
H = H[(raw.state_fips <= 56) & raw.state_fips.isin(keep)]; assert len(H) == len(D) and (H.year.to_numpy() == D.year.to_numpy()).all()
for c in ("medcost", "rentown", "employ", "bills", "food"): D[c] = H[c].to_numpy()
D["cost_barrier"] = D.medcost.map({1: 1, 2: 0}); D["renter"] = D.rentown.map({2: 1, 1: 0}); D["cant_pay"] = D.bills.map({1: 1, 2: 0}); D["food_short"] = D.food.map({1: 1, 2: 1, 3: 1, 4: 0, 5: 0}); D["owner_nobarrier"] = np.where(D.renter.notna() & D.cost_barrier.notna(), (D.renter == 0) & (D.cost_barrier == 0), np.nan)
sh = D[D.year == 2021].groupby("ageg").wt.sum() / D[D.year == 2021].wt.sum()
def std(g, c): q = [(sh[a], *m(h, c)) for a, h in g.groupby("ageg")]; return sum(s*x for s, x, _ in q), np.sqrt(sum((s*e)**2 for s, _, e in q))
def table(d, a, b, L):
    rows = []
    for l, k in L:
        g = d[d[l] == k]; A, B = g[g.year == a], g[g.year == b]; (x, e), (y, f) = std(A, "any"), std(B, "any"); (u, i), (v, j) = std(A, "dpw_cap"), std(B, "dpw_cap"); T = d[d[l].notna()]
        rows.append((l, k, 100*A.wt.sum()/T[T.year == a].wt.sum(), 100*B.wt.sum()/T[T.year == b].wt.sum(), 100*x, 100*y, 100*(y-x), 196*np.hypot(e, f), 100*(v/u-1), 196*np.hypot(i/u, j/v)*v/u))
    return pd.DataFrame(rows, columns="group value share_a share_b any_a any_b change moe dpw_pct dpw_moe".split())
if __name__ == "__main__":
    t = table(D, 2021, 2025, [(l, k) for l in ("cost_barrier", "renter", "owner_nobarrier") for k in (0, 1)]); t.to_csv(R / "results/cost_people.csv", index=False); print("2021 -> 2025, 44 states\n", t.round(1).to_string())
    print("\nPlacebo-style earlier window 2019 -> 2021\n", table(D[D.state_fips.isin(set(D[D.year == 2019].state_fips))], 2019, 2021, [(l, k) for l in ("cost_barrier", "renter") for k in (0, 1)]).round(1).to_string())
    s = D[D.food_short.notna()]; ok = set(s[s.year == 2022].state_fips) & set(s[s.year == 2025].state_fips); s = s[s.state_fips.isin(ok)]; print(f"\n2022 -> 2025, {len(ok)} states that asked both years\n", table(s, 2022, 2025, [(l, k) for l in ("cant_pay", "food_short") for k in (0, 1)]).round(1).to_string())
    # income rank: place each bracket on the income ladder each year, so inflation drift cannot matter
    out = {}
    for y in (2021, 2025):
        g = D[(D.year == y) & D.incg.between(1, 7) & D.ageg.between(2, 5)]; w = g.groupby("incg").wt.sum(); edge = np.r_[0, (w.cumsum() / w.sum()).to_numpy()]
        for c in ("any", "dpw_cap"):
            cum = np.r_[0, np.cumsum([m(h, c)[0] * w[k] for k, h in g.groupby("incg")]) / w.sum()]; from scipy.interpolate import PchipInterpolator as I; f = I(edge, cum); out[c, y] = [float(f(b) - f(a)) * 4 for a, b in ((0, .25), (.25, .5), (.5, .75), (.75, 1))]
    print("\nAges 25-64 by income RANK quarter (poorest to richest)"); print("any drink change:", [round(100*(b-a), 1) for a, b in zip(out["any", 2021], out["any", 2025])], "| drinks/week change %:", [round(100*(b/a-1), 1) for a, b in zip(out["dpw_cap", 2021], out["dpw_cap", 2025])])
    d = D[D.year.isin([2021, 2025]) & D.owner_nobarrier.notna()]; A, B = d[d.year == 2021], d[d.year == 2025]
    for c in ("any", "dpw_cap"):
        tot = std(B, c)[0] - std(A, c)[0]; un = std(B[B.owner_nobarrier == 1], c)[0] - std(A[A.owner_nobarrier == 1], c)[0]; base = std(A[A.owner_nobarrier == 1], c)[0]; rel = un / base * std(A, c)[0]
        print(f"{c}: total change {tot:+.3f}; if everyone had moved like unsqueezed owners {un:+.3f} (same points) or {rel:+.3f} (same percent) -> share beyond unsqueezed {100*(1-un/tot):.0f}% / {100*(1-rel/tot):.0f}%")
