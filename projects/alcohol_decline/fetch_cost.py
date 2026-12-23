"""BLS prices (US, 4 regions) and Consumer Expenditure alcohol spending by income fifth -> raw/bls/cost_*.json, clean/cost_series.csv"""
import json, urllib.request
from pathlib import Path
import pandas as pd
R = Path(__file__).resolve().parents[2] / "data/alcohol_decline"
S = {f"CUUR0000{c}": f"us_{n}" for c, n in {"SA0": "all", "SAF116": "alcohol", "SEFW": "alc_home", "SEFW01": "beer_home", "SEFW02": "spirits_home", "SEFW03": "wine_home", "SEFX": "alc_away", "SAF11": "food_home", "SEFV": "food_away", "SEHA": "rent", "SAH1": "shelter"}.items()}
S |= {f"CUUR0{r}00{c}": f"r{r}_{n}" for r in "1234" for c, n in {"SA0": "all", "SAF116": "alcohol", "SEHA": "rent"}.items()}
CE = {f"CXU{i}LB010{q}M": f"ce_{n}_{q}" for i, n in {"ALCBEVG": "alcohol", "TOTALEXP": "total", "FOODAWAY": "foodaway"}.items() for q in range(1, 7)}
def pull(name, ids, a, z):
    p = R / f"raw/bls/cost_{name}_{a}.json"
    if not p.exists():
        q = urllib.request.Request("https://api.bls.gov/publicAPI/v2/timeseries/data/", json.dumps({"seriesid": ids, "startyear": str(a), "endyear": str(z), "annualaverage": True}).encode(), {"Content-Type": "application/json"})
        p.write_bytes(urllib.request.urlopen(q, timeout=60).read())
    j = json.loads(p.read_text()); print(name, a, j["status"], j["message"][:3]); return j["Results"]["series"] if j["Results"] else []
if __name__ == "__main__":
    rows = []; N = S | CE
    for name, d in (("cpi", S), ("ce", CE)):
        for a, z in ((2010, 2019), (2020, 2026)):
            for s in pull(name, list(d), a, z):
                m = {}
                for o in s["data"]:
                    if o["value"] in ("-", ""): continue
                    m.setdefault(int(o["year"]), {})[o["period"]] = float(o["value"])
                for y, v in m.items():
                    mm = [v[k] for k in v if k not in ("M13", "S03", "S01", "S02", "A01")]; val = v.get("M13", v.get("A01", v.get("S03", sum(mm)/len(mm) if mm else None))); rows.append((N[s["seriesID"]], y, val, len(mm)))
    t = pd.DataFrame(rows, columns=["series", "year", "value", "months"]); t.to_csv(R / "clean/cost_series.csv", index=False); print(t.pivot(index="series", columns="year", values="value").loc[:, 2015:].round(1).to_string()); print(t[(t.year >= 2025)].groupby(["year"]).months.agg(["min", "max"]))
