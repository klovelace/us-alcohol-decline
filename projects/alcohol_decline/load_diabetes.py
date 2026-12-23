"""Diabetes answer (DIABETE4) from the CDC person files, in the same row order as brfss_person_YEAR. Usage: load_diabetes.py YEAR"""
import sys, zipfile, json, numpy as np, pandas as pd
from pathlib import Path
R = Path(__file__).resolve().parents[2]/"data/alcohol_decline"
y = int(sys.argv[1]); f = next((R/f"raw/brfss_person/{y}").glob("*.[zZ]*")); out = []
import re; t = re.sub(r"\s+", " ", re.sub(r"<[^>]*>", " ", (R/f"raw/layouts/l{y%100}.html").read_text(encoding="latin1"))); m = re.search(r"(\d+) DIABETE4 1 ", t); p = int(m.group(1))
with zipfile.ZipFile(f) as z, z.open(z.infolist()[0]) as h:
    buf = h.readline(); w = len(buf)
    while True:
        buf += h.read(w*20000-len(buf))
        if not buf: break
        a = np.frombuffer(buf[:len(buf)//w*w], dtype="S1").reshape(-1, w); assert (a[:, -1] == b"\n").all(); out.append(a[:, p-1].copy()); buf = b""
v = pd.to_numeric(pd.Series(np.concatenate(out)).str.decode("ascii").str.strip(), errors="coerce"); b = pd.read_parquet(R/f"clean/brfss_person_{y}.parquet", columns=["state_fips", "wt"]); assert len(b) == len(v)
pd.DataFrame({"diab": v}).to_parquet(R/f"clean/brfss_diab_{y}.parquet"); g = v.isin([1, 2, 3, 4]); r = (b.wt*(v == 1))[g].groupby(b.state_fips).sum()/b.wt[g].groupby(b.state_fips).sum()*100
F = {2: "AK", 6: "CA", 12: "FL", 36: "NY", 48: "TX", 54: "WV", 8: "CO"}; J = {(q["locationabbr"]): float(q["data_value"]) for q in json.load(open(R/"raw/brfss/DIABETE4.json")) if q["year"] == str(y) and q["response"] == "Yes" and q["break_out"] == "Overall" and q.get("data_value")}
print(y, "column", p, "| US % diabetic", round(100*(b.wt*(v == 1))[g].sum()/b.wt[g].sum(), 2), "| ours v published", {F[s]: (round(r[s], 1), J.get(F[s])) for s in F if s in r.index})
