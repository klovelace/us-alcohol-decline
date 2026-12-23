"""Download raw public data. Usage: fetch.py {medicaid|brfss|census|bls|bea|enroll}. Existing files are reused."""
import sys, json, time, urllib.request, urllib.parse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
RAW = Path(__file__).resolve().parents[2] / "data/alcohol_decline/raw"
def get(url, data=None, tries=3):
    for i in range(tries):
        try:
            h = {"User-Agent": "python-urllib research script"}
            if data is not None: h["Content-Type"] = "application/json"
            r = urllib.request.Request(url, headers=h, data=None if data is None else json.dumps(data).encode())
            return urllib.request.urlopen(r, timeout=50).read()
        except Exception as e:
            if i == tries - 1: raise RuntimeError(f"{url[:120]}: {e}")
            time.sleep(2 * (i + 1))
def save(p, url):
    p = RAW / p
    if not p.exists():
        b = get(url); p.write_bytes(b)
    print(p.name, p.stat().st_size, flush=True)
BRANDS = ["OZEMPIC","WEGOVY","RYBELSUS","MOUNJARO","ZEPBOUND","TRULICITY","VICTOZA","SAXENDA","BYDUREON","BYETTA",
          "ADLYXIN","SOLIQUA","XULTOPHY","LIRAGLUT","EXENATID","SEMAGLUT","TIRZEPAT","TANZEUM","FOUNDAYO","ORFORGLI"]
def medicaid():
    ids = {}
    s = json.loads(get("https://data.medicaid.gov/api/1/search?fulltext=state%20drug%20utilization%20data&page-size=60"))
    for v in s["results"].values():
        t = v.get("title", "")
        if t.startswith("State Drug Utilization Data 20"): ids[int(t[-4:])] = v["identifier"]
    def one(y):
        out = RAW / f"medicaid/glp1_{y}.json"
        if out.exists(): return f"{y} cached"
        rows, off = [], 0
        while True:
            q = {"conditions": [{"groupOperator": "or", "conditions": [
                 {"property": "product_name", "operator": "like", "value": b + "%"} for b in BRANDS]}],
                 "limit": 8000, "offset": off, "schema": False, "keys": True}
            d = json.loads(get(f"https://data.medicaid.gov/api/1/datastore/query/{ids[y]}/0", q))
            rows += d["results"]; off += len(d["results"])
            if not d["results"] or off >= d["count"]: break
        assert len(rows) == d["count"], (y, len(rows), d["count"])
        out.write_text(json.dumps(rows)); return f"{y} {len(rows)} rows"
    with ThreadPoolExecutor(5) as ex:
        for r in ex.map(one, [y for y in sorted(ids) if y >= 2011]): print(r, flush=True)
def brfss():
    ids = ["DRNKANY5","DRNKANY6","_RFBING5","_RFBING6","_RFDRHV4","_RFDRHV5","_RFDRHV6","_RFDRHV7","_RFDRHV8","_RFDRHV9",
           "_TOTINDA","DIABETE3","DIABETE4","_BMI5CAT","_PAINDEX","_PAINDX1","_PAINDX2","_PAINDX3"]
    sel = "year,locationabbr,questionid,response,break_out,break_out_category,sample_size,data_value,confidence_limit_low,confidence_limit_high,data_value_type"
    def one(q):
        p = RAW / f"brfss/{q}.json"
        if not p.exists():
            rows = []
            while True:
                b = json.loads(get("https://data.cdc.gov/resource/dttw-5yxu.json?" + urllib.parse.urlencode(
                    {"$select": sel, "$where": f"questionid='{q}'", "$limit": 50000, "$offset": len(rows), "$order": ":id"})))
                rows += b
                if len(b) < 50000: break
            p.write_text(json.dumps(rows))
        return q, p.stat().st_size
    with ThreadPoolExecutor(5) as ex:
        for r in ex.map(one, ids): print(*r, flush=True)
def census():
    b = "https://www2.census.gov/programs-surveys/popest/datasets/"
    save("census/2010_2020.csv", b + "2010-2020/state/asrh/SC-EST2020-ALLDATA6.csv")
    save("census/2020_2025.csv", b + "2020-2025/state/asrh/sc-est2025-alldata6.csv")
def bls():
    F = [f for f in range(1, 57) if f not in (3, 7, 14, 43, 52)]
    lau = [f"LAUST{f:02d}0000000000003" for f in F]
    jobs = [("cpi", ["CUUR0000SA0","CUUR0000SAF116","CUUR0000SEFW","CUUR0000SEFX"])] + [(f"lau{i}", lau[i:i+25]) for i in (0, 25, 50)]
    for n, s in jobs:
        for a, z in ((2007, 2016), (2017, 2026)):
            p = RAW / f"bls/{n}_{a}.json"
            if not p.exists():
                d = get("https://api.bls.gov/publicAPI/v2/timeseries/data/", {"seriesid": s, "startyear": str(a), "endyear": str(z), "annualaverage": True})
                j = json.loads(d)
                assert j["status"] == "REQUEST_SUCCEEDED", j["message"]
                p.write_bytes(d); print(p.name, len(d), j["message"][:2], flush=True)
def bea():
    save("bea/SARPP.zip", "https://apps.bea.gov/regional/zip/SARPP.zip")
def enroll():
    d = json.loads(get("https://data.medicaid.gov/api/1/metastore/schemas/dataset/items/6165f45b-ca93-5bb5-9d06-db29c692a360"))
    print(d["title"]); save("medicaid/enrollment.csv", d["distribution"][0]["downloadURL"])
globals()[sys.argv[1]]()
