"""Single-year age (_AGE80, two columns before _AGE_G in every layout) -> clean/brfss_age80_YEAR.parquet, same row order. Usage: load_age80.py YEAR"""
import sys, zipfile
import numpy as np, pandas as pd
from load_brfss_person import R, L, Y
y = int(sys.argv[1]); p = L["ageg"][1][Y.index(y)] - 2; o = []
with zipfile.ZipFile(next((R / f"raw/brfss_person/{y}").glob("*.[zZ]*"))) as z, z.open(z.infolist()[0]) as h:
    f = h.readline(); w = len(f); b = f + h.read(w*19999)
    while b: a = np.frombuffer(b, "S1").reshape(-1, w); o.append(np.ascontiguousarray(a[:, p-1:p+1]).view("S2").ravel().astype(int)); b = h.read(w*20000)
a = np.concatenate(o); d = pd.read_parquet(R / f"clean/brfss_person_{y}.parquet", columns=["ageg"]); assert len(a) == len(d)
g = np.digitize(a, [25, 35, 45, 55, 65]) + 1; print(y, "agrees with CDC age group:", round((g == d.ageg).mean(), 5), a.min(), a.max()); pd.DataFrame({"age": a}).to_parquet(R / f"clean/brfss_age80_{y}.parquet")
