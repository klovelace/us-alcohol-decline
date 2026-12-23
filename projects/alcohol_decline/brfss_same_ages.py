"""BRFSS in NSDUH's age bands, and whether the two surveys' age gaps differ."""
from check_2025_drop import D, m, R
import pandas as pd, numpy as np
D["age"] = pd.concat([pd.read_parquet(R/f"clean/brfss_age80_{y}.parquet") for y in range(2019, 2026)], ignore_index=True).age.reindex(D.index); e = {}
for g, lo, hi in (("18-25", 18, 25), ("26-34", 26, 34), ("35-49", 35, 49), ("50-64", 50, 64), ("65+", 65, 99), ("18-49", 18, 49), ("50+", 50, 99), ("18+", 18, 99)):
    for c in ("any", "dpw_cap"): e[g, c] = {y: m(D[(D.year == y) & D.age.between(lo, hi)], c) for y in range(2021, 2026)}
    v, w = e[g, "any"], e[g, "dpw_cap"]; print(f"{g:6}", [round(100*v[y][0], 1) for y in v], *(f"| {str(y)[2:]}-25 {100*(v[2025][0]-v[y][0]):+.1f} +/-{196*np.hypot(v[2025][1], v[y][1]):.1f}" for y in (2021, 2022, 2024)), "| dpw", [round(w[y][0], 2) for y in w])
for y in (2021, 2022, 2024): a, b = e["18-49", "any"], e["50+", "any"]; print("extra fall 18-49 v 50+", y, f"{100*((a[2025][0]-a[y][0])-(b[2025][0]-b[y][0])):+.1f} +/-{196*np.sqrt(a[2025][1]**2+a[y][1]**2+b[2025][1]**2+b[y][1]**2):.1f}")
