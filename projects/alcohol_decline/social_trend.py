"""Socialising time (BLS time-use API) against alcohol sales. Series identified by matching published values, and weekday/weekend by their weighted average."""
import json, urllib.request
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[2] / "data/alcohol_decline"; I = {"TUU10101AA01013951": "all", "TUU10101AA01013956": "weekday", "TUU10101AA01013954": "weekend"}; o = []
for a, b in ((2003, 2012), (2013, 2022), (2023, 2026)):
    q = urllib.request.Request("https://api.bls.gov/publicAPI/v2/timeseries/data/", json.dumps({"seriesid": list(I), "startyear": str(a), "endyear": str(b)}).encode(), {"Content-Type": "application/json"})
    o += [(I[s["seriesID"]], int(d["year"]), float(d["value"])*60) for s in json.loads(urllib.request.urlopen(q, timeout=60).read())["Results"]["series"] for d in s["data"] if d["value"] != "-"]
t = pd.DataFrame(o, columns=["s", "year", "min"]).pivot(index="year", columns="s", values="min").sort_index(); assert list(t["all"].round()[[2003, 2015, 2025]]) == [47, 41, 35]; print("max gap, weighted weekday/weekend vs all (minutes):", round(((5*t.weekday+2*t.weekend)/7-t["all"]).abs().max(), 2))
n = pd.read_csv(R / "clean/national_year.csv").set_index("year"); t["sales"] = n.ethanol_gal_pc21_total; t.to_csv(R / "clean/socializing_minutes.csv"); print(t.round(2).to_string())
for a, b in ((2003, 2019), (2019, 2021), (2021, 2024), (2021, 2025)): print(a, b, "socialising %+.0f%%" % (100*(t["all"][b]/t["all"][a]-1)), "weekend %+.0f%%" % (100*(t.weekend[b]/t.weekend[a]-1)), "sales %+.1f%%" % (100*(t.sales[b]/t.sales[a]-1)))
