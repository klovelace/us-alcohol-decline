"""MARIJAN1 (days used marijuana in past 30, optional CDC module) -> clean/brfss_mj_YEAR.parquet, same row order as the person files. Usage: YEAR"""
import sys, zipfile
import numpy as np, pandas as pd
from load_brfss_person import R
P = {2019: 415, 2020: 312, 2021: 394, 2022: 371, 2023: 583, 2024: 359, 2025: 521}; Q = {2019: 672, 2020: 613, 2021: 656, 2022: 665, 2023: 677, 2024: 646, 2025: 613}; y = int(sys.argv[1]); o = []; q = []
with zipfile.ZipFile(next((R/f"raw/brfss_person/{y}").glob("*.[zZ]*"))) as z, z.open(z.infolist()[0]) as h:
    f = h.readline(); w = len(f); b = f + h.read(w*19999)
    while b: a = np.frombuffer(b, "S1").reshape(-1, w); g = lambda p: np.ascontiguousarray(a[:, p-1:p+1]).view("S2").ravel(); o.append(g(P[y])); q.append(g(Q[y])); b = h.read(w*20000)
c = lambda x: pd.to_numeric(pd.Series(np.concatenate(x)).str.decode("ascii").str.strip(), errors="coerce"); d = pd.DataFrame({"mj": c(o), "qv": c(q)}); assert len(d) == len(pd.read_parquet(R/f"clean/brfss_person_{y}.parquet", columns=["ageg"]))
print(y, "asked", d.mj.notna().sum(), "codes ok:", set(d.mj.dropna().unique()) <= set(range(1, 31)) | {77, 88, 99}, "versions", d.qv.value_counts().to_dict()); d.to_parquet(R/f"clean/brfss_mj_{y}.parquet")
