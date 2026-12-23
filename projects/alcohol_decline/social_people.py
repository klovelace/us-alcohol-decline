"""Loneliness/household and drinking. BRFSS 'how often do you feel lonely' (2023-25, states that asked), living alone / marital status (2021-25), HINTS isolation (2022, 2024). Isolation is not the same as time spent socialising."""
import glob, zipfile, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from load_brfss_person import R, Y
from check_2025_drop import D, m, keep
C = {"lonely": {2023: 615, 2024: 351, 2025: 561}, "marital": {2021: 175, 2022: 168, 2023: 186, 2024: 186, 2025: 167}}
from concurrent.futures import ThreadPoolExecutor
def col(y):
    o = {k: [] for k in C if y in C[k]}
    with zipfile.ZipFile(next((R / f"raw/brfss_person/{y}").glob("*.[zZ]*"))) as z, z.open(z.infolist()[0]) as h:
        first = h.readline(); w = len(first); b = first + h.read(w*19999)
        while b:
            a = np.frombuffer(b, "S1").reshape(-1, w); [o[k].append(a[:, C[k][y]-1].copy()) for k in o]; b = h.read(w*20000)
    d = pd.read_parquet(R / f"clean/brfss_person_{y}.parquet", columns=["state_fips"]); q = pd.DataFrame({k: pd.to_numeric(pd.Series(np.concatenate(v)).str.decode("ascii").str.strip(), errors="coerce") for k, v in o.items()}); assert len(q) == len(d)
    return y, q[(d.state_fips <= 56) & d.state_fips.isin(keep)]
if __name__ == "__main__":
    for c in C: D[c] = np.nan
    with ThreadPoolExecutor(3) as ex:
        for y, q in ex.map(col, [2021, 2023, 2024, 2025]):
            for c in q: assert len(q) == (D.year == y).sum(); D.loc[D.year == y, c] = q[c].to_numpy()
    print("lonely codes", D.lonely.value_counts().sort_index().to_dict(), "| marital codes", D.marital.value_counts().sort_index().to_dict()); D["lon"] = D.lonely.map({1: 1, 2: 1, 3: 1, 4: 0, 5: 0}); D["single"] = D.marital.map({1: 0, 6: 0, 2: 1, 3: 1, 4: 1, 5: 1})
    sh = D[D.year == 2021].groupby("ageg").wt.sum() / D[D.year == 2021].wt.sum()
    def std(g, c): q = [(sh[a], *m(h, c)) for a, h in g.groupby("ageg")]; return sum(s*x for s, x, _ in q), np.sqrt(sum((s*e)**2 for s, _, e in q))
    s = D[D.lon.notna()]; ok = set.intersection(*[set(s[s.year == y].state_fips) for y in (2023, 2025)]); s = s[s.state_fips.isin(ok)]; print("states asking lonely in 2023 and 2025:", len(ok))
    for lab, d, a in (("lon", s, 2023), ("single", D[D.single.notna()], 2021)):
        S = {y: m(d[d.year == y], lab)[0] for y in (a, 2025)}; print(f"\n{lab}: share {100*S[a]:.1f}% ({a}) -> {100*S[2025]:.1f}% (2025)"); r = {}
        for k in (0, 1):
            g = d[d[lab] == k]; A, B = g[g.year == a], g[g.year == 2025]; (x, e), (y, f) = std(A, "any"), std(B, "any"); u, v = std(A, "dpw_cap")[0], std(B, "dpw_cap")[0]; r[k] = (x, u); print(f"  {lab}={k}: any {100*x:.1f} -> {100*y:.1f} ({100*(y-x):+.1f} +/-{196*np.hypot(e, f):.1f}); drinks/wk {u:.2f} -> {v:.2f} ({100*(v/u-1):+.0f}%)")
        print(f"  effect of the share changing, holding rates fixed: {100*(S[2025]-S[a])*(r[1][0]-r[0][0]):+.2f} points any drink, {(S[2025]-S[a])*(r[1][1]-r[0][1]):+.3f} drinks/wk")
