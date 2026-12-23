"""Read CDC BRFSS person files (fixed width) -> one small parquet per year. Column positions from CDC's variable-layout pages. Usage: load_brfss_person.py YEAR"""
import sys, zipfile
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[2] / "data/alcohol_decline"
Y = [2019, 2020, 2021, 2022, 2023, 2024, 2025]
L = {"state_fips": (2, [1]*7), "month": (2, [19]*7), "iyear": (4, [23]*7), "wt": (10, [1751,1751,1751,1751,1749,1749,1749]), "age5": (2, [1981,1980,1983,1981,2065,1977,1977]),
     "ageg": (1, [1986,1985,1988,1986,2070,1982,1982]), "sex": (1, [1980,1979,1982,1980,2064,1976,1976]), "race": (1, [1976,1975,1978,1976,2060,1972,1972]), "educ": (1, [2005,2004,2007,2005,2089,2001,2001]),
     "incg": (1, [2006,2005,2008,2006,2090,2002,2002]), "alcday": (3, [214,208,214,239,229,257,208]), "avedrnk": (2, [217,211,217,242,232,260,211]), "drnkany": (1, [2009,2008,2012,2038,2094,2047,2006]),
     "drnkwk": (5, [2014,2013,2017,2043,2099,2052,2011]), "binge": (1, [2013,2012,2016,2042,2098,2051,2010]), "heavy": (1, [2019,2018,2022,2048,2104,2057,2016]), "totinda": (1, [2020,1903,1904,1904,1902,1902,1902]),
     "bmi": (4, [1998,1997,2000,1998,2082,1994,1994]), "smoke": (1, [2008,2007,2010,2020,2092,2020,2004]), "genhlth": (1, [101]*7), "menthlth": (2, [104]*7), "metro": (1, [1402]*7), "urban": (1, [1403]*7)}
def load(y):
    f = next((R / f"raw/brfss_person/{y}").glob("*.[zZ]*")); k = Y.index(y); parts = []
    with zipfile.ZipFile(f) as z, z.open(z.infolist()[0]) as h:
        first = h.readline(); w = len(first); buf = first
        while True:
            buf += h.read(w * 20000 - len(buf))
            if not buf: break
            a = np.frombuffer(buf[: len(buf) // w * w], dtype="S1").reshape(-1, w)
            assert (a[:, -1] == b"\n").all(), "row width drift"
            parts.append({n: np.ascontiguousarray(a[:, p[k]-1:p[k]-1+ln]).view(f"S{ln}").ravel() for n, (ln, p) in L.items()}); buf = b""
    d = pd.DataFrame({n: pd.to_numeric(pd.Series(np.concatenate([q[n] for q in parts])).str.decode("ascii").str.strip(), errors="coerce").astype("float64") for n in L})
    d["year"] = y; d.to_parquet(R / f"clean/brfss_person_{y}.parquet"); return d
if __name__ == "__main__":
    y = int(sys.argv[1]); d = load(y); print(y, len(d), "wt sum", round(d.wt.sum()/1e6, 2), "|", {c: d[c].value_counts(dropna=False).sort_index().head(6).to_dict() for c in ("drnkany","totinda","smoke","ageg","incg")}, "drnkwk max", sorted(d.drnkwk.dropna().unique())[-3:], "alcday", sorted(d.alcday.dropna().unique())[-4:])
