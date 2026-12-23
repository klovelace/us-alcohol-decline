"""Add hardship/housing columns from the BRFSS person files -> clean/brfss_hardship_YEAR.parquet (same row order). Usage: load_hardship.py YEAR"""
import sys, zipfile
import numpy as np, pandas as pd
from load_brfss_person import R, Y
C = {"medcost": [110,110,111,111,111,111,111], "rentown": [175,169,177,170,188,188,169], "employ": [188,182,190,183,201,201,182], "bills": [0,0,0,367,619,355,565], "food": [0,0,0,366,618,354,564]}
y = int(sys.argv[1]); k = Y.index(y); L = []
with zipfile.ZipFile(next((R / f"raw/brfss_person/{y}").glob("*.[zZ]*"))) as z, z.open(z.infolist()[0]) as h:
    first = h.readline(); w = len(first); buf = first + h.read(w * 19999)
    while buf:
        a = np.frombuffer(buf, "S1").reshape(-1, w); L.append({n: a[:, p[k]-1].copy() for n, p in C.items() if p[k]}); buf = h.read(w * 20000)
d = pd.DataFrame({n: pd.to_numeric(pd.Series(np.concatenate([q[n] for q in L])).str.decode("ascii").str.strip(), errors="coerce") for n in L[0]})
b = pd.read_parquet(R / f"clean/brfss_person_{y}.parquet"); assert len(b) == len(d); d.to_parquet(R / f"clean/brfss_hardship_{y}.parquet")
v = lambda c, yes, ok: round(100 * (b.wt * (d[c] == yes))[d[c].isin(ok)].sum() / b.wt[d[c].isin(ok)].sum(), 1)
print(y, "cost kept from doctor", v("medcost", 1, (1, 2)), "| renters", v("rentown", 2, (1, 2, 3)), "| employed", v("employ", 1, range(1, 9)), "| retired", v("employ", 7, range(1, 9)), "| retired among 65+", round(100*(d.employ[b.ageg == 6] == 7).mean(), 1), *([ "| can't pay bills", v("bills", 1, (1, 2)), "| food ran short codes", d.food.value_counts().sort_index().to_dict(), "states", b.state_fips[d.food.notna()].nunique()] if "bills" in d else []))
