from check_2025_drop import D, m, R
import pandas as pd, numpy as np
D["age"] = pd.concat([pd.read_parquet(R/f"clean/brfss_age80_{y}.parquet") for y in range(2019, 2026)], ignore_index=True).age.reindex(D.index)
for lab, lo, hi in (("18+", 18, 99), ("18-25", 18, 25), ("26+", 26, 99), ("18-34", 18, 34), ("35-44", 35, 44), ("45-64", 45, 64), ("65+", 65, 99)):
    for c in ("any", "bin"): e = {y: m(D[(D.year == y) & D.age.between(lo, hi)], c) for y in range(2021, 2026)}; print(f"{lab:6}{c:5}", " ".join(f"{100*v[0]:.1f}" for v in e.values()), f"| 24-25 {100*(e[2025][0]-e[2024][0]):+.1f} +/-{196*np.hypot(e[2025][1], e[2024][1]):.1f}")
