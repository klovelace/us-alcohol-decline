"""Build the alcohol-decline study files from data/alcohol_decline/raw (run fetch.py first)."""
import json, zipfile, calendar
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2] / "data/alcohol_decline"; RAW = ROOT / "raw"; OUT = ROOT / "clean"; OUT.mkdir(exist_ok=True)
FIPS = dict(zip([1,2,4,5,6,8,9,10,11,12,13,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,44,45,46,47,48,49,50,51,53,54,55,56],
  "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split()))
STATES = sorted(FIPS.values()); Y0, Y1 = 2000, 2025
idx = pd.MultiIndex.from_product([STATES, range(Y0, Y1 + 1)], names=["state", "year"])
P = pd.DataFrame(index=idx)
def add(df): # join on state, year; duplicates are an error
    global P
    assert not df.index.duplicated().any(), df.columns
    P = P.join(df, how="left")

# --- alcohol sales (NIAAA). Ethanol gallons are recomputed from totals, not the rounded per-capita field.
rows = [t for t in (l.split() for l in open(RAW / "niaaa/pcyr1970-2024.txt")) if len(t) == 14 and t[0].isdigit()]
a = pd.DataFrame(rows, columns="year fips bev gal eth pop14 pc14 dec14 pop21 pc21 dec21 src abv ethv".split()).replace(".", np.nan).astype(float)
a["bev"] = a.bev.map({1: "spirits", 2: "wine", 3: "beer", 4: "total"}); a["year"] = a.year.astype(int)
a["pcfix"] = a.eth / a.pop21; a["pcvar"] = a.ethv / a.pop21
def wide(d, keys):
    w = d.pivot(index=keys, columns="bev", values=["pcfix", "pcvar"])
    w.columns = [f"ethanol_gal_pc21_{b}" + ("_varabv" if v == "pcvar" else "") for v, b in w.columns]
    return w
s = a[a.fips.isin(FIPS)].assign(state=lambda d: d.fips.map(FIPS))
add(wide(s, ["state", "year"]))
tot = s[s.bev == "total"].set_index(["state", "year"])
add(tot[["eth", "pop21"]].rename(columns={"eth": "ethanol_gal_total", "pop21": "pop21_niaaa"}))
src = s[s.bev != "total"].pivot(index=["state", "year"], columns="bev", values="src").sort_index()
add((src.groupby(level="state").diff().fillna(0) != 0).any(axis=1).astype(int).rename("flag_sales_source_changed").to_frame())
N = wide(a[a.fips == 99], "year")

# --- alcohol tax revenue (Census STC, $1000s, state fiscal years)
h = pd.read_excel(RAW / "stc/hist.xlsx", header=0, skiprows=[1])
h = h[h.State != 0]; h["state"] = h.Name.str[:2]; h = h[h.state.isin(STATES)]
h["alc_tax_rev_fy_kusd"] = pd.to_numeric(h.T10, errors="coerce").where(lambda x: x >= 0)
t = h.assign(year=h.Year.astype(int)).set_index(["state", "year"])[["alc_tax_rev_fy_kusd"]]
fl = []
for y in (2023, 2024, 2025):      # DC is only in the annual flat files
    L = [l.strip().split(",") for l in open(RAW / f"stc/{y}.txt")]; hd = L[0]
    r = next(x for x in L if x[0] == "T10"); fl.append((y, dict(zip(hd, r))))
for y, r in fl:
    for st in STATES:
        v = float(r[st]) if r[st] not in ("X", "") else np.nan
        if (st, y) in t.index:
            assert abs(t.loc[(st, y), "alc_tax_rev_fy_kusd"] - v) < 0.06 * max(v, 1) , (st, y, v, t.loc[(st, y)])
        else: t.loc[(st, y), "alc_tax_rev_fy_kusd"] = v
add(t)
P["alc_tax_usd_per_ethanol_gal"] = P.alc_tax_rev_fy_kusd * 1000 / P.ethanol_gal_total

# --- BRFSS (crude prevalence, %)
Q = {"drank30": (["DRNKANY5", "DRNKANY6"], "Yes"), "binge": (["_RFBING5", "_RFBING6"], "Yes"),
     "heavy": ([f"_RFDRHV{i}" for i in range(4, 10)], "Meet criteria"), "exercise": (["_TOTINDA"], "Yes"),
     "diabetes": (["DIABETE3", "DIABETE4"], "Yes"), "obese": (["_BMI5CAT"], "Obese"),
     "aerobic150": (["_PAINDEX", "_PAINDX1", "_PAINDX2", "_PAINDX3"], None)}
B = []
for name, (ids, resp) in Q.items():
    d = pd.concat([pd.DataFrame(json.load(open(RAW / f"brfss/{i}.json"))) for i in ids])
    if name == "aerobic150" or name == "heavy":
        print(name, d.response.unique().tolist())
    if resp is None: d = d[d.response.str.contains("Participated|Yes", regex=True) & ~d.response.str.contains("not|No", regex=True)]
    elif resp == "Yes": d = d[d.response == "Yes"]
    else: d = d[d.response.str.startswith(resp) if name != "heavy" else d.response.str.match(r"(Meet|Yes)")]
    B.append(d.assign(measure=name))
B = pd.concat(B).rename(columns={"locationabbr": "state", "data_value": "pct", "confidence_limit_low": "ci_low", "confidence_limit_high": "ci_high",
     "sample_size": "n_yes", "break_out": "group", "break_out_category": "group_type"})
for c in ("pct", "ci_low", "ci_high", "n_yes"): B[c] = pd.to_numeric(B[c])
B["year"] = B.year.astype(int)
B = B[B.state.isin(STATES)][["state", "year", "measure", "group_type", "group", "pct", "ci_low", "ci_high", "n_yes"]]
k = ["state", "year", "measure", "group_type", "group"]
assert not B.duplicated(k).any(), B[B.duplicated(k, keep=False)].head()
B.sort_values(k).to_csv(OUT / "brfss_state_year_group.csv", index=False)
o = B[B.group_type == "Overall"].pivot(index=["state", "year"], columns="measure", values="pct"); o.columns = [f"brfss_{c}_pct" for c in o]; add(o)
g = B[(B.group_type == "Age Group") & B.measure.isin(["drank30", "binge"])].copy()
g["c"] = "brfss_" + g.measure + "_pct_" + g.group.str.replace("-", "_").str.replace("+", "plus")
add(g.pivot(index=["state", "year"], columns="c", values="pct"))

# --- cannabis policy
c = pd.read_csv(RAW / "policy/cannabis_dates.csv", parse_dates=["adult_use_legal_date", "first_retail_sale_date"]).set_index("state")
yr = P.index.get_level_values("year"); st = P.index.get_level_values("state")
for col, out in (("adult_use_legal_date", "cannabis_legal"), ("first_retail_sale_date", "cannabis_retail")):
    d = pd.Series(st).map(c[col]).values
    days = np.array([366 if calendar.isleap(y) else 365 for y in yr])
    end = pd.to_datetime([f"{y+1}-01-01" for y in yr]).values
    P[f"{out}_share_of_year"] = np.nan_to_num(np.clip((end - d) / np.timedelta64(1, "D"), 0, days) / days)
P["cannabis_first_retail_year"] = pd.Series(st).map(c.first_retail_sale_date.dt.year).values

# --- Medicaid GLP-1 (state x quarter)
m = pd.concat([pd.DataFrame(json.load(open(f))) for f in sorted((RAW / "medicaid").glob("glp1_*.json"))])
m["n"] = pd.to_numeric(m.number_of_prescriptions); m["spend"] = pd.to_numeric(m.total_amount_reimbursed)
m["year"] = m.year.astype(int); m["quarter"] = m.quarter.astype(int); m["supp"] = m.n.isna()
m["cls"] = np.where(m.product_name.str.upper().str.match(r"WEGOVY|SAXENDA|ZEPBOUND"), "obesity", "diabetes")
m = m[m.state.isin(STATES)]
q = m.groupby(["state", "year", "quarter", "cls"]).agg(rx=("n", "sum"), supp=("supp", "sum"), spend=("spend", "sum")).unstack("cls")
q.columns = [f"glp1_{cl}_{v}" for v, cl in q.columns]
qi = pd.MultiIndex.from_product([STATES, range(2011, 2027), range(1, 5)], names=["state", "year", "quarter"])
q = q.reindex(qi); q = q[~((q.index.get_level_values(1) == 2026) & (q.index.get_level_values(2) > 2))].fillna(0)
e = pd.read_csv(RAW / "medicaid/enrollment.csv", dtype=str)
e["year"] = e["Reporting Period"].str[:4].astype(int); e["quarter"] = (e["Reporting Period"].str[4:6].astype(int) + 2) // 3
e["enr"] = pd.to_numeric(e["Total Medicaid Enrollment"].str.replace(",", "")); e["u"] = e["Preliminary or Updated"] == "U"
e = e[e.enr > 0].sort_values("u").drop_duplicates(["State Abbreviation", "Reporting Period"], keep="last").rename(columns={"State Abbreviation": "state"})
q = q.join(e.groupby(["state", "year", "quarter"]).enr.mean().rename("medicaid_enrollment"))
for cl in ("obesity", "diabetes"): q[f"glp1_{cl}_rx_per_1000"] = q[f"glp1_{cl}_rx"] / q.medicaid_enrollment * 1000
q.to_csv(OUT / "medicaid_glp1_state_quarter.csv")
y = q[q.index.get_level_values("year") <= Y1].groupby(["state", "year"]).agg(glp1_obesity_rx=("glp1_obesity_rx", "sum"), glp1_diabetes_rx=("glp1_diabetes_rx", "sum"), medicaid_enrollment=("medicaid_enrollment", "mean"))
for cl in ("obesity", "diabetes"): y[f"glp1_{cl}_rx_per_1000"] = y[f"glp1_{cl}_rx"] / y.medicaid_enrollment * 1000
add(y.add_prefix("medicaid_").rename(columns={"medicaid_medicaid_enrollment": "medicaid_enrollment"}))

# Medicaid obesity-drug coverage. Lists reproduce KFF's counts (16 states Oct 2025; 13 in Jan 2026). First quarter is OBSERVED USE, not a legal date.
OCT25 = "CA DE KS MA MI MN MO MS NH PA RI SC TN UT VA WI".split(); ENDED = {"CA": "2026-01-01", "NH": "2026-01-01", "PA": "2026-01-01", "SC": "2026-01-01", "NC": "2025-10-01"}
r = q.glp1_obesity_rx_per_1000; pol = []
for s_ in STATES:
    ever = s_ in OCT25 or s_ == "NC"; z = r[s_]; on = z[z >= 0.5].index[0] if ever and (z >= 0.5).any() else None
    pol.append(dict(state=s_, covered_oct2025=int(s_ in OCT25), covered_jan2026=int(ever and (s_ == "NC" or s_ not in ENDED)), coverage_ended=ENDED.get(s_, ""),
        coverage_resumed="2025-12" if s_ == "NC" else "", first_quarter_use_ge_0_5_per_1000=f"{on[0]}Q{on[1]}" if on else ""))
pol = pd.DataFrame(pol); pol.to_csv(OUT / "policy_medicaid_glp1_obesity.csv", index=False)
c.reset_index().to_csv(OUT / "policy_cannabis.csv", index=False)

# --- demographics (Census population estimates; 2010-2019 and 2020+ are different vintages)
def pop(f, ys):
    d = pd.read_csv(RAW / f"census/{f}"); d = d[d.STATE.isin(FIPS) & (d.ORIGIN != 0) | d.STATE.isin(FIPS) & (d.ORIGIN == 0)]
    d["state"] = d.STATE.map(FIPS)
    l = d.melt(["state", "SEX", "ORIGIN", "RACE", "AGE"], [f"POPESTIMATE{i}" for i in ys], "year", "pop"); l["year"] = l.year.str[-4:].astype(int); return l
d = pd.concat([pop("2010_2020.csv", range(2010, 2020)), pop("2020_2025.csv", range(2020, 2026))])
T = d[(d.SEX == 0) & (d.ORIGIN == 0)]; gb = ["state", "year"]
D = pd.DataFrame({"population": T.groupby(gb)["pop"].sum()})
for n, lo, hi in (("18_20", 18, 20), ("21_34", 21, 34), ("35_49", 35, 49), ("50_64", 50, 64), ("65plus", 65, 200)):
    D[f"pct_age_{n}"] = T[T.AGE.between(lo, hi)].groupby(gb)["pop"].sum() / D.population * 100
D["pct_female"] = d[(d.SEX == 2) & (d.ORIGIN == 0)].groupby(gb)["pop"].sum() / D.population * 100
D["pct_hispanic"] = d[(d.SEX == 0) & (d.ORIGIN == 2)].groupby(gb)["pop"].sum() / D.population * 100
nh = d[(d.SEX == 0) & (d.ORIGIN == 1)]
for n, r in (("white_nh", 1), ("black_nh", 2), ("asian_nh", 4)): D[f"pct_{n}"] = nh[nh.RACE == r].groupby(gb)["pop"].sum() / D.population * 100
add(D)

# --- income, price level, unemployment, CPI
def bea(z, f, line, name):
    b = pd.read_csv(zipfile.ZipFile(RAW / f"bea/{z}.zip").open(f), encoding="latin1"); b = b[pd.to_numeric(b.LineCode, errors="coerce") == line]
    b["fips"] = b.GeoFIPS.str.extract(r"(\d+)")[0].astype(int) / 1000; b = b[b.fips.isin(FIPS)]; b["state"] = b.fips.map(FIPS)
    l = b.melt("state", [x for x in b if x.isdigit()], "year", name); l["year"] = l.year.astype(int); l[name] = pd.to_numeric(l[name], errors="coerce")
    return l.set_index(["state", "year"])
add(bea("SAINC", "SAINC1__ALL_AREAS_1929_2025.csv", 3, "income_pc_usd")); add(bea("SARPP", "SARPP_STATE_2008_2025.csv", 1, "price_parity_all_items"))
u = [(FIPS[int(s["seriesID"][5:7])], int(x["year"]), float(x["value"])) for f in (RAW / "bls").glob("lau*.json") for s in json.load(open(f))["Results"]["series"] for x in s["data"] if x["period"] == "M13" and x["value"] != "-"]
add(pd.DataFrame(u, columns=["state", "year", "unemployment_pct"]).set_index(["state", "year"]))
nm = {"CUUR0000SA0": "cpi_all", "CUUR0000SAF116": "cpi_alcohol", "CUUR0000SEFW": "cpi_alcohol_home", "CUUR0000SEFX": "cpi_alcohol_away"}
C = pd.DataFrame([(int(x["year"]), nm[s["seriesID"]], float(x["value"])) for f in (RAW / "bls").glob("cpi*.json") for s in json.load(open(f))["Results"]["series"] for x in s["data"] if x["period"] == "M13" and x["value"] != "-"], columns=["year", "k", "v"]).pivot(index="year", columns="k", values="v")
C["real_alcohol_price_2019eq100"] = (C.cpi_alcohol / C.cpi_all) / (C.cpi_alcohol / C.cpi_all)[2019] * 100
N[N.index >= 1990].join(C).to_csv(OUT / "national_year.csv")
P["income_pc_real2024_usd"] = P.income_pc_usd / pd.Series(yr, index=P.index).map(C.cpi_all) * C.cpi_all[2024]
tp = P.groupby(level="state").alc_tax_usd_per_ethanol_gal.pct_change(fill_method=None).abs()
P["flag_tax_jump_over_25pct"] = (tp > .25).astype(int)
sp = P.groupby(level="state").ethanol_gal_pc21_total.pct_change(fill_method=None).abs()
P["flag_sales_jump_over_8pct"] = (sp > .08).astype(int)
P.to_csv(OUT / "state_year_panel.csv")
print(P.shape)
